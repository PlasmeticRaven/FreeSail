"""Milestone 3b, package 23: the view's geometry (spec 3b §8).

`client/projection.js` is pure functions with no DOM, so its geometry is tested here by
running it in Node on the ship graph and snapshot the server serves (`freesail.api.
queries`). Where Node is not installed those tests are skipped; the Python tests of the
fields the projection reads always run.

- Goose-winging drawn true (spec M3 §9 item 13): the lee clew hauled up to the yard, the
  weather clew sheeted home, the sail a triangle whose foot rises to the lee yardarm.
- The fixed scale (item 14): the frame is the ship file's full rig, so spars sent down
  and yards braced round leave the bounds as they were.
- The draw order (spec M0-M2 §12 item 9): sails by the depth of their centre along the
  view axis, a class tie-break, and a staysail that crosses a mast cut in two there.
- Bowlines drawn faintly from the leech forward when hauled; the ringtail boom at the
  spanker's boom end.
- Package 30b: the storm mizzen, a jib-headed sail on a stay with no run to another spar,
  placed from its file's geometry; a wreck cleared away not drawn.
- Package 75 (B5.1, docs/design/Build-Ships.md §6): a hull whose file gives a profile drawn
  from it, in strips; her masts' feet on her drawn decks and her bowsprit from her stem head;
  every other hull drawn as before; the lifts of every yard drawn faint.
- Package 75 (B5.6, §6 "The form's drawing"): the strips on the stations the server serves
  (freesail/ship/form.py's), down to the drawn depth; the stern by its type, the quarter
  galleries, the stern lights, the head and the channel wale; a lower mast's foot behind the
  near side; the hull below the water drawn three ways, hidden by the sea by default.
- Package 75 (B5.2, docs/design/Design-ShipsEngineExtensions.md §6.1), on the fixture
  `frigate_with_mizen_yard()` (tests/rig_fixtures.py): the mizen course cut at the mast swung
  whole about its mast on its file's corners, its yard slung at its truss with the bare fore
  part to windward, its lifts from the yard's after part, its sheet to the taffrail; brailed to
  the mast and up under the yard, furled along it, reefed from the foot; the frame equal across
  states; a whole lateen with its cut drawn as a standing lug to leeward.
- Package 75 (B5.3, Ext §6.2), on the same fixture and on the profiled files with its yards cut
  on their own spars: each yard under the bowsprit or the jib-boom at its station, hanging
  under its spar; the spritsail hung from its yard, the sprit topsail's clews at the spritsail
  yard's arms, every foot above the water; the braces up to the fore top, the spritsail's
  sheets aft to the side, the lifts to the spar's end; each sorted at its own middle; and, by
  the lead's ruling of 2026-10-29, the bowsprit stood from the profile's stem head as long as
  the file has it, the jib-boom from its end.
- Package 75 (B5.5, Ext §17.6), on the fixture `frigate_with_driver()`: the driver of the 64 and
  the 74 cut at the mast, its throat and peak swung about the mast, its tack at the boom's jaws
  and its clew along the boom, the boom swung by its sheet; its head along the mizen yard's line
  and on along Steel's driver yard; brailed to the mast and furled along its head; its sheet from
  the boom's end to the taffrail; the yard laid on the course's corners whichever sail is bent,
  through the engine's shift and back; the frame holding the boom's swing beyond the taffrail
  across states.
- Package 75 (Ext §17.11, which replaces §17.6's "the boom lies amidships"): the driver's boom
  rigged in, on the booms with the driver below, not drawn, nor its sheet, as a spare on the booms
  is not; its swing kept in the frame, so that the view does not rescale at the shift; with it
  out, or with no key on its file, everything as B5.5 drew it; through the game's own routes.
- Package 75 (the 64's stage B): each of those cases run on her own files as well as the fixture
  where it applies, the mizen's and the driver's on `sixty-four.yaml`, the yards under the
  bowsprit's on both; the sprit topsail, whose yards stand far apart fore and aft, drawn to its
  file's area along the slant between them (Ext §6.2, risk 9).
- Package 75 (the hull step's landing, SW-2 with SW-2b.2; the lead's point 10): every file on its
  own lines, the hull's cases run on all ten, a hull with no profile on an in-test document
  (`WITHOUT_PROFILE`); the parts a file rightly has none of asserted exactly
  (`RIGHTLY_WITHOUT`); a band following the side between its heights, and its face taken from
  the whole of it; the head closed to the stem; every boom's swing in the frame and its sheet to
  the taffrail, old beside new; and the painter's order of her closed body, what stands on the head
  after its plate, a face seen from inside first, the stern seen from abaft last, a bulkhead only
  from its open side.
- Package 75 (the viewer step for the rig's lines, the lead's ruling of 2026-10-31): on all ten,
  each sheet and brace that comes down to the side ends on her drawn rail, a line past the stem or
  abaft her stern at the stem head or the taffrail, each read from the stations the server serves;
  a stay led to the stem lands on the stem head, a head sail on it is tacked there, and its foot
  stands clear of the rail; a sheet that comes across her is drawn at its far end's depth;
  the cutter's, the lugger's and the smack's level bowsprits rooted at the rail at the stem, beside
  their sheets' heights; a graph with no profile, the boats among them, as before; the frame
  unmoved across states, and no figure with no number.
- Package 75 (the owner's word of 2026-11-05): every boom on a hull drawn from her profile topped
  up BOOM_STEEVE_DEG above the level from its jaws, its sail's foot along it, so that it clears her
  taffrail on all but the frigate-36, whose file hangs its jaws too low; the razee's spanker's and
  the driver's clews on its line at their files' feet, off their filed corners, recorded; a graph
  with no profile, its boom level as before.
- Package 75 (B5.4, Ext §6.3 to §6.5), on the fixture `brig_with_settee()`: the settee on its yard
  drawn from its corners as its cut, slung a third along its head on the mast, swung by its sheet to
  the lee of the tack with its slings on its yard's side (against the mast while the yard hangs to
  windward), aloft unless its yard is lowered to be dipped, gathered under its yard in the gear and
  furled along it; its sheet to a block a fathom abaft the clew at its floor (the lead's ruling on
  the bilander's §17 lead item 4); its derrick from the yard's after part; the dry main yard above
  it in every state; the frame across states; the dip in stays through the game's own doors; and no
  committed file carrying the key, until the bilander's.
- Package 75 (B4, the shared guards at her landing): the bilander's rows in the tables kept by file,
  each measured on her file by its case's own arithmetic: her bowsprit, her tier of ports, her
  wale's chord, her lines on the rail and her settee's sheet to its block (its place outboard of
  her round counter a recorded departure, for the lead, gone since her counter is drawn: below),
  her storm staysail on the stem, her quarterdeck's breast; her round stern with its lights and
  no gallery, the near quarter's light seen abeam; no boom; and hers the one committed file with
  a settee.
- Package 75 (the lead's ruling (11) of 2026-11-09): her round counter drawn to its filed
  half-breadths (`form.stern.counter_hb_m`, freesail/ship/form.py), every other file's served
  stations as they were; her settee's block now inside her rail, her lights on her counter.
- Package 75 (B7, the shared guards at her step 4): the 74's rows in the tables kept by file, each
  measured on her file by its case's own arithmetic: her bowsprit, her three tiers of ports, her
  wale's chord, her three bulkheads as the 64's, her lower gallery's foot cut to her stern's line,
  her lines on the rail as the 64's, her driver's boom (a lateen cut's, as the 64's) the one that
  goes rigged in and the one topped up over her taffrail, and no gaff sail on a boom.
- Package 90 (V1; docs/design/Plan-Package90.md §6, Design-Package90-Engine.md §2 and §11), on the
  engine's probes with the key its step A1a reads (`dipping`): the whole lateen three-cornered on
  its cut, its yard from car to penne slung a third of its length from the car on its mast's raked
  line, on the side the game serves it hanging (`lug_side`); its cloth to leeward on either hand,
  so against its mast on the bad, and to windward held aback; brailed up and furled aloft under its
  yard, never lowered; peaked up its mast abaft it while it is shifted round by itself, as the game
  serves the shift; its sheet to the side its cloth lies on; the frame across states; one filed
  with no cut cut from its yard and its area.
"""

from __future__ import annotations

import copy
import json
import math
import random
import shutil
import subprocess
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml
from rig_fixtures import (
    DRIVER_YARD_M,
    SPREAD,
    SPRIT_TOPSAIL_HANG_M,
    SPRIT_TOPSAIL_STATION,
    SPRITSAIL_FOOT_ABOVE_WATER_M,
    SPRITSAIL_HANG_M,
    SPRITSAIL_STATION,
    brig_with_settee,
    brig_with_settee_doc,
    frigate_with_driver,
    frigate_with_driver_doc,
    frigate_with_mizen_yard,
    frigate_with_mizen_yard_doc,
    polacre_probe_doc,
    tartane_probe_doc,
    three_decker_probe,
    write_ship,
    xebec_probe_doc,
)

from freesail import orders
from freesail.api import queries
from freesail.api.session import attach_systems, make_ship, make_world
from freesail.combat import ports as lee_ports
from freesail.core.world import Scenario
from freesail.evolutions import Runner
from freesail.evolutions.trim import (
    LOOSE_FOOTED_LEAD_AFT_M,
    TRIM_RANGE,
    set_sheet_angle,
    sheet_geometry,
)
from freesail.physics.wind import Wind, WindParams
from freesail.ship import form
from freesail.ship.loader import ship_from_dict
from freesail.ship.parts import LineState, SailState
from freesail.ship.profile import deck_at, interp
from freesail.ship.schema import HullStern
from freesail.world.boats import errands_boat, put_in_tow, take_aboard
from freesail.world.ports import BoatState

ROOT = Path(__file__).resolve().parents[1]
PROJECTION = ROOT / "client" / "projection.js"
FRIGATE = "data/ships/frigate-36.yaml"
SCHOONER = "data/ships/topsail-schooner.yaml"
CUTTER = "data/ships/cutter.yaml"  # package 32b: the four ships
BRIG = "data/ships/brig.yaml"
LUGGER = "data/ships/lugger.yaml"  # package 57
SIXTY_FOUR = "data/ships/sixty-four.yaml"  # package 75: the pilot's two files
RAZEE = "data/ships/razee-44.yaml"
PILOT = [SIXTY_FOUR, RAZEE]
MERCHANT_BRIG = "data/ships/merchant-brig.yaml"  # and the rest of the eight (SW-2, SW-2b.2)
PRIVATEER = "data/ships/privateer-schooner.yaml"
SMACK = "data/ships/smack.yaml"
NEUFCHATEL = "data/ships/hermaphrodite-brig.yaml"  # package 75, B2: the Prince de Neufchatel
BILANDER = "data/ships/bilander.yaml"  # package 75, B4: the bilander
SEVENTY_FOUR = "data/ships/seventy-four.yaml"  # package 75, B7: the Bellerophon
# package 90, the tartane (her builder): the trader and the guarda-costa, one hull in two files
TARTANE = "data/ships/tartane.yaml"
COASTGUARD_TARTANE = "data/ships/coastguard-tartane.yaml"
TARTANES = (TARTANE, COASTGUARD_TARTANE)
DIANA = "data/ships/corvette-20.yaml"  # package 90: the corvette Diana
CONCEPCION = "data/ships/three-decker.yaml"  # package 90: the three-decker Concepción
# package 90, the xebec (her builder): the King's and the trader, one hull in two files
XEBEC = "data/ships/xebec.yaml"
MERCHANT_XEBEC = "data/ships/merchant-xebec.yaml"
XEBECS = (XEBEC, MERCHANT_XEBEC)
# package 90, the polacre (her builder): the trader and the polacre of war, one hull in two files
POLACRE = "data/ships/polacre.yaml"
POLACRE_OF_WAR = "data/ships/polacre-of-war.yaml"
POLACRES = (POLACRE, POLACRE_OF_WAR)
# The files whose driver is Steel's boomsail on a lateen cut at the mast, her boom named by the cut
# (Ext §17): the 64's since her stage B, and the 74's (package 75, B7)
LATEEN_DRIVEN = {SIXTY_FOUR, SEVENTY_FOUR}
EVERY_SHIP = sorted(f"data/ships/{p.name}" for p in (ROOT / "data" / "ships").glob("*.yaml"))
# the ships' boats (package 82, item 4: `boat-*.yaml`, a lug on one mast, no bowsprit and
# no gaff sail; her drawing is that package's last step)
BOATS = [p for p in EVERY_SHIP if "/boat-" in p]
# every ship carries a profile since the hull step; a ship landing joins by it
PROFILED = [p for p in EVERY_SHIP if p not in BOATS]
NODE = shutil.which("node")
needs_node = pytest.mark.skipif(NODE is None, reason="Node is not installed")


def run_js(tmp_path: Path, data: dict, body: str):
    """Run `body` in Node with `P` the projection module and `d` the data; the value it
    returns comes back as JSON."""
    src = tmp_path / "data.json"
    src.write_text(json.dumps(data))
    script = (
        f"const P = require({json.dumps(str(PROJECTION))});\n"
        f"const d = JSON.parse(require('fs').readFileSync({json.dumps(str(src))}, 'utf8'));\n"
        f"const out = (function () {{ {body} }})();\n"
        "process.stdout.write(JSON.stringify(out));\n"
    )
    res = subprocess.run(
        [NODE, "-e", script], capture_output=True, text=True, encoding="utf-8", timeout=60
    )
    assert res.returncode == 0, res.stderr
    return json.loads(res.stdout)


WIND_ON_THE_LARBOARD_BOW = math.radians(-60.0)


def ship_state(ship, awa=WIND_ON_THE_LARBOARD_BOW, tack="larboard") -> dict:
    """The graph and a snapshot-shaped state for a bare ship (no World), with the wind
    and tack given rather than sailed to."""
    graph = queries.ship_graph(ship)
    snap = {
        "ship": {"tack": tack, "heel": 0.0},
        "wind": {"apparent_angle": awa},
        "sails": [
            {
                "id": s.id,
                "state": s.state.value,
                "reefs": s.reefs,
                "sheet_angle": s.sheet_angle,
                "backed": s.backed,
                "lug_side": s.lug_side,  # package 57
            }
            for s in ship.sails.values()
        ],
        "spars": [
            {
                "id": s.id,
                "state": "sent_down" if s.sent_down else "sound",
                "brace_angle": s.brace_angle,
                "rigged_out": s.rigged_out,
            }
            for s in ship.spars.values()
        ],
        "lines": [
            {"id": ln.id, "state": ln.state.value, "hauled": ln.hauled}
            for ln in ship.lines.values()
        ],
        "evolutions_in_progress": [],
    }
    return {"graph": graph, "snap": snap}


def without_profile(data: dict) -> dict:
    """A state's graph, or a graph, as no file serves it since the hull step: its hull with no
    profile and no stations, so that the viewer's branch for one stays under test on an in-test
    document, and the fixtures cut before any file had a profile stand on what they were cut on."""
    hull = (data["graph"] if "graph" in data else data)["hull"]
    hull.pop("profile", None)
    hull.pop("stations", None)
    return data


# ---------------------------------------------------------------------------
# The fields the projection reads
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("path", [FRIGATE, SCHOONER, CUTTER, BRIG])
def test_the_graph_and_snapshot_carry_what_the_view_reads(path):
    world = make_world(7, path, Scenario(wind_from_deg=0.0, wind_speed_kn=10.0))
    graph = queries.ship_graph(world.ship)
    snap = queries.snapshot(world)
    booms = [s for s in graph["spars"] if s["class"] == "studdingsail_boom"]
    if path != CUTTER:  # the cutter carries no studding sails (package 32b)
        assert booms
    assert all(s["rigged_out"] is False for s in booms)  # rigged in at the start
    assert all(s["rigged_out"] is True for s in graph["spars"] if s["class"] == "boom")
    assert all("rigged_out" in s for s in snap["spars"])
    bowlines = [ln for ln in graph["lines"] if ln["class"] == "bowline"]
    assert bowlines and all("hauled" in ln for ln in graph["lines"])
    assert all(ln["state"] == "free" for ln in bowlines)  # rove, not hauled out
    assert all("shivering" in s for s in snap["sails"])


# ---------------------------------------------------------------------------
# Goose-winging drawn true
# ---------------------------------------------------------------------------


@needs_node
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_a_goose_winged_sail_is_a_triangle_with_its_foot_rising_to_leeward(tmp_path, tack):
    ship = make_ship(FRIGATE)
    ship.sails["fore.course"].state = SailState.GOOSE_WINGED
    awa = math.radians(60.0 if tack == "starboard" else -60.0)
    data = ship_state(ship, awa=awa, tack=tack)
    got = run_js(
        tmp_path,
        data,
        """
        const sk = P.buildSkeleton(d.graph, d.snap);
        const f = sk.figures.find(x => x.kind === 'sail' && x.id === 'fore.course');
        const y = sk.spars['fore.yard'];
        return {corners: f.corners, path: f.path, centre: f.centre, a: y.a, b: y.b};
        """,
    )
    a, b = got["a"], got["b"]  # larboard and starboard yardarms
    weather_arm, lee_arm = (b, a) if tack == "starboard" else (a, b)
    tri = [p[-1] for p in got["path"]]  # the path's corners in order
    assert len(tri) == 4 and tri[0] == tri[-1]  # closed: three corners
    lee, weather, clew = tri[0], tri[1], tri[2]
    # the head along the yard, its ends nine-tenths of the way out to the yardarms as the
    # ship file's course is cut (package 37n: the earings inside the yardarms)
    mid = [(p + q) / 2.0 for p, q in zip(a, b, strict=True)]

    def inside(arm):
        return [m + 0.9 * (x - m) for m, x in zip(mid, arm, strict=True)]

    assert lee == pytest.approx(inside(lee_arm)) and weather == pytest.approx(inside(weather_arm))
    assert clew[0] == pytest.approx(weather[0]) and clew[1] == pytest.approx(weather[1])
    assert clew[2] < weather_arm[2] - 5.0  # the weather clew sheeted home, well below
    # the foot rises from the weather clew to the lee clew, hauled up to the yard
    assert lee[2] > clew[2]
    corners = got["corners"]
    stbd_clew, larb_clew = corners[2], corners[3]  # a sheet finds its clew by side
    hauled_up = larb_clew if tack == "starboard" else stbd_clew
    assert hauled_up == lee
    # its centre lies out to weather, as physics/sails.py puts the goose-wing's force
    side = 1.0 if tack == "starboard" else -1.0
    assert side * got["centre"][1] > 0.0


# ---------------------------------------------------------------------------
# The fixed scale
# ---------------------------------------------------------------------------


@needs_node
@pytest.mark.parametrize("facing_deg", [0.0, 90.0, 225.0])
def test_the_scale_is_the_full_rigs_whatever_is_sent_down_or_braced(tmp_path, facing_deg):
    ship = make_ship(FRIGATE)
    ship.sails["fore.topsail"].state = SailState.SET
    as_rigged = ship_state(ship)
    for spar in ship.spars.values():
        if spar.cls == "topgallant_mast":
            spar.sent_down = True
        if spar.is_yard:
            spar.brace_angle = spar.brace_limit
    struck = ship_state(ship)
    body = f"""
        const f = {math.radians(facing_deg)};
        const b = s => P.project(P.buildSkeleton(d[s].graph, d[s].snap), f, 0).bounds;
        const drawn = s => P.buildSkeleton(d[s].graph, d[s].snap).figures.filter(
            x => x.kind === 'spar' && x.id.includes('topgallant')).length;
        return {{rigged: b('rigged'), struck: b('struck'),
                n1: drawn('rigged'), n2: drawn('struck')}};
    """
    got = run_js(tmp_path, {"rigged": as_rigged, "struck": struck}, body)
    assert got["n1"] > 0 and got["n2"] == 0  # the topgallant masts and yards are not drawn
    for k in ("minX", "maxX", "minY", "maxY"):
        assert got["struck"][k] == pytest.approx(got["rigged"][k], abs=1e-6), k


# ---------------------------------------------------------------------------
# The draw order
# ---------------------------------------------------------------------------


@needs_node
def test_sails_are_drawn_far_to_near_by_their_centres(tmp_path):
    ship = make_ship(FRIGATE)
    for sid in ship.groups["plain sail"]:
        ship.sails[sid].state = SailState.SET
    for spar in ship.spars.values():
        if spar.is_yard:
            spar.brace_angle = -0.8 * spar.brace_limit
    data = ship_state(ship)
    got = run_js(
        tmp_path,
        data,
        """
        const f = 2.3;
        const sk = P.buildSkeleton(d.graph, d.snap);
        const proj = P.makeProjector(f, 0);
        const sc = P.project(sk, f, 0);
        const centres = {};
        const key = x => x.id + (x.piece ? ':' + x.piece : '');
        sk.figures.filter(x => x.kind === 'sail').forEach(
            x => { centres[key(x)] = proj(x.sortAt || x.centre).depth; });
        return sc.figures.filter(x => x.kind === 'sail').map(
            x => [key(x), x.depth, centres[key(x)]]);
        """,
    )
    depths = [d for _, d, _ in got]
    assert depths == sorted(depths, reverse=True)  # far first
    for sid, depth, centre in got:
        assert depth == pytest.approx(centre), sid  # each by its centre


@needs_node
def test_a_tie_in_depth_is_broken_by_class(tmp_path):
    figs = [
        {"kind": "sail", "cls": "studding", "depth": 1.0, "id": "a"},
        {"kind": "spar", "cls": "yard", "depth": 1.0, "id": "b"},
        {"kind": "sail", "cls": "square", "depth": 1.0, "id": "c"},
        {"kind": "sail", "cls": "jibheaded", "depth": 1.0, "id": "d"},
        {"kind": "sail", "cls": "gaff", "depth": 1.0, "id": "e"},
        {"kind": "hull", "depth": 1.0, "id": "f"},
        {"kind": "sail", "cls": "square", "depth": 5.0, "id": "g"},
    ]
    got = run_js(tmp_path, {"figs": figs}, "return P.sortFigures(d.figs).map(f => f.id);")
    assert got == ["g", "f", "d", "e", "c", "a", "b"]


@needs_node
def test_a_staysail_that_crosses_a_mast_is_drawn_in_two_parts(tmp_path):
    ship = make_ship(FRIGATE)
    ship.sails["main.topmast_staysail"].state = SailState.SET
    data = ship_state(ship)
    whole = run_js(
        tmp_path,
        data,
        """
        const sk = P.buildSkeleton(d.graph, d.snap);
        return sk.figures.filter(x => x.id === 'main.topmast_staysail').map(x => x.corners);
        """,
    )
    assert len(whole) == 1  # as rigged it lies between the fore and main masts
    xs = [c[0] for c in whole[0]]
    # step the main mast forward into the staysail's cloth: it now crosses the mast
    for s in data["graph"]["spars"]:
        if s["id"] == "main.mast":
            s["x_m"] = (min(xs) + max(xs)) / 2.0
    got = run_js(
        tmp_path,
        data,
        """
        const sk = P.buildSkeleton(d.graph, d.snap);
        const parts = sk.figures.filter(x => x.id === 'main.topmast_staysail');
        const mx = parts[0].cut;  // the raked mast's x at the sail's centre height
        const sc = P.project(sk, 0.4, 0);
        const mine = sc.figures.filter(x => x.id === 'main.topmast_staysail');
        return {mx: mx,
                parts: parts.map(p => ({piece: p.piece, xs: p.path.map(s => s[s.length - 1][0])})),
                projected: mine.map(x => [x.piece, x.depth]),
                d: P.pathData(mine[0].path, true)};
        """,
    )
    assert abs(got["mx"] - (min(xs) + max(xs)) / 2.0) < 2.0  # at the mast, raked
    pieces = {p["piece"]: p["xs"] for p in got["parts"]}
    assert set(pieces) == {"forward", "abaft"}
    assert min(pieces["forward"]) >= got["mx"] - 1e-9
    assert max(pieces["abaft"]) <= got["mx"] + 1e-9
    depths = dict(got["projected"])
    assert depths["forward"] != pytest.approx(depths["abaft"])  # each in its own place
    assert got["d"].startswith("M") and " L" in got["d"] and got["d"].endswith("Z")


# ---------------------------------------------------------------------------
# Bowlines and the ringtail boom
# ---------------------------------------------------------------------------


@needs_node
def test_a_bowline_is_drawn_forward_from_the_leech_only_when_hauled(tmp_path):
    ship = make_ship(FRIGATE)
    ship.sails["main.topsail"].state = SailState.SET
    for spar in ship.spars.values():
        if spar.is_yard:
            spar.brace_angle = spar.brace_limit  # braced up for the starboard tack
    free = ship_state(ship, awa=math.radians(50.0), tack="starboard")
    line = ship.lines["main.topsail.bowline.starboard"]
    line.state, line.hauled = LineState.BELAYED, 1.0
    hauled = ship_state(ship, awa=math.radians(50.0), tack="starboard")
    body = """
        const lines = s => P.buildSkeleton(d[s].graph, d[s].snap).figures.filter(
            x => x.kind === 'line' && x.cls === 'bowline');
        const sk = P.buildSkeleton(d.hauled.graph, d.hauled.snap);
        const sail = sk.figures.find(x => x.id === 'main.topsail');
        return {free: lines('free').length, hauled: lines('hauled').map(x => [x.id, x.pts]),
                corners: sail.corners, fore: sk.spars['fore.mast'].x};
    """
    got = run_js(tmp_path, {"free": free, "hauled": hauled}, body)
    assert got["free"] == 0
    assert [h[0] for h in got["hauled"]] == ["main.topsail.bowline.starboard"]
    start, end = got["hauled"][0][1]
    b, c = got["corners"][1], got["corners"][2]  # the starboard leech
    assert start == pytest.approx([(b[i] + c[i]) / 2 for i in range(3)])
    assert end[0] > start[0]  # forward
    assert end[0] == pytest.approx(got["fore"], abs=1.0)  # to the mast ahead


@needs_node
@pytest.mark.parametrize(("path", "gaff_boom"), [(FRIGATE, "mizzen.boom"), (SCHOONER, "main.boom")])
def test_the_ringtail_boom_is_at_the_gaff_sails_boom_end(tmp_path, path, gaff_boom):
    ship = make_ship(path)
    host = next(s for s in ship.sails.values() if s.roles.get("boom") == gaff_boom)
    host.state = SailState.SET
    set_sheet_angle(ship, host, math.radians(60.0))  # through the sheet (package 32e)
    ringtail = ship.sails["ringtail"]
    ringtail.state = SailState.SET
    ship.spars["ringtail_boom"].rigged_out = True
    data = ship_state(ship, awa=math.radians(-150.0), tack="larboard")
    got = run_js(
        tmp_path,
        data,
        f"""
        const sk = P.buildSkeleton(d.graph, d.snap);
        const rb = sk.spars['ringtail_boom'], gb = sk.spars['{gaff_boom}'];
        const f = sk.figures.find(x => x.id === 'ringtail');
        return {{rb: [rb.a, rb.b], gb: [gb.a, gb.b], corners: f.corners}};
        """,
    )
    (ra, rb), (ga, gb) = got["rb"], got["gb"]
    assert ra == pytest.approx(gb)  # from the boom end, not the mast
    out = [rb[i] - ra[i] for i in range(3)]
    along = [gb[i] - ga[i] for i in range(3)]
    cos = sum(o * a for o, a in zip(out, along, strict=True)) / (
        math.dist(rb, ra) * math.dist(gb, ga)
    )
    assert cos == pytest.approx(1.0)  # run out along the boom
    assert rb[1] > 0.0  # to leeward (the wind on the larboard quarter)
    assert got["corners"][3] == pytest.approx(gb)  # the ringtail's inner clew at the boom end


# ---------------------------------------------------------------------------
# The storm mizzen (package 30b): a jib-headed sail on a stay with no run
# ---------------------------------------------------------------------------


def storm_mizzen_state(state: SailState = SailState.SET) -> dict:
    """The frigate with the storm mizzen bent in the spanker's place and the mizzen storm
    staysail set beside it, the wind on the larboard bow; her profile taken away, for these cases
    read the sail off its file. On her drawn deck (the stay's foot 1.80 m to 3.94 m, on her
    quarterdeck; the tack to her rail): see
    `test_her_storm_mizzens_foot_stands_clear_of_her_drawn_deck`."""
    ship = make_ship(FRIGATE)
    ship.sails["mizzen.spanker"].state = SailState.UNBENT
    for sid in ("storm_mizzen", "mizzen.storm_staysail"):
        ship.sails[sid].state = state
        set_sheet_angle(ship, ship.sails[sid], math.radians(20.0))
    return without_profile(ship_state(ship))


STORM_MIZZEN_BODY = """
    const sk = P.buildSkeleton(d.graph, d.snap);
    const f = id => sk.figures.filter(x => x.kind === 'sail' && x.id === id);
    const sm = f('storm_mizzen');
    return {n: sm.length, corners: sm.length ? sm[0].corners : null,
            path: sm.length ? sm[0].path : null,
            staysail: f('mizzen.storm_staysail').map(x => x.corners),
            stay: sk.stays['storm_mizzen.stay'], mizzen: sk.spars['mizzen.mast'],
            deck: d.graph.hull.deck_height_m};
"""


@needs_node
def test_the_storm_mizzen_is_drawn_from_its_file_on_its_vertical_stay(tmp_path):
    """The owner's report, playtest 10's finding 2: the storm mizzen's stay is of the
    mizzen mast and runs to no other spar (Luce 1884 ch. X: "hooked under the after
    trestle-tree, and set up on deck"), and the viewer drew it as a forestay, the sail lying
    on the mizzen storm staysail. It is placed from its file: the luff up the stay abaft the
    mast from a tack four feet above the deck, the foot aft towards the taffrail, the
    triangle's area and centre the file's."""
    ship = make_ship(FRIGATE)
    spec = next(s for s in ship.spec.sails if s.id == "storm_mizzen")
    mast_x = next(s for s in ship.spec.spars if s.id == "mizzen.mast").x_m
    got = run_js(tmp_path, storm_mizzen_state(), STORM_MIZZEN_BODY)
    assert got["n"] == 1  # drawn, whole: it crosses no mast
    tack, head, clew = got["corners"]
    stay = got["stay"]
    mizzen_head = got["mizzen"]["head"]
    # the stay hangs abaft the mizzen, parallel to it, from its head to the deck
    assert stay["abaft"] is True
    assert stay["head"][2] == pytest.approx(mizzen_head[2])
    assert stay["foot"][2] == pytest.approx(got["deck"])
    assert mast_x - 1.0 < stay["foot"][0] < mast_x
    # the luff lies along the stay; the tack four feet above the deck (the generator's)
    assert tack[1] == 0.0 and head[1] == 0.0
    assert tack[2] == pytest.approx(got["deck"] + 4 * 0.3048, abs=0.05)
    assert head[2] < mizzen_head[2]
    assert abs(head[0] - tack[0]) < 2.0  # nearly upright, as the raked mast is
    # the foot runs aft, to leeward (the wind on the larboard bow: to starboard)
    assert clew[0] < tack[0] - 4.0 and clew[1] > 0.0 and clew[2] == pytest.approx(tack[2])
    # the file's area and centre
    area = 0.5 * math.dist(tack, head) * math.dist(tack, clew)
    assert area == pytest.approx(spec.area_m2, rel=0.05)
    centre = [(tack[i] + head[i] + clew[i]) / 3 for i in range(3)]
    # a little abaft the file's centre: the stay stands abaft the mast, and the mast rakes aft
    assert spec.x_m - 1.2 < centre[0] < spec.x_m
    assert centre[2] == pytest.approx(spec.centre_height_m, abs=0.1)
    # and not on the mizzen storm staysail, which runs forward on the mizzen stay
    (mss,) = got["staysail"]
    assert all(c[0] > mast_x for c in mss)


@needs_node
def test_the_storm_mizzen_furled_is_drawn_as_a_bundle_at_its_luff(tmp_path):
    got = run_js(tmp_path, storm_mizzen_state(SailState.FURLED), STORM_MIZZEN_BODY)
    assert got["n"] == 1
    xs = [p[-1][0] for p in got["path"]]
    assert max(xs) - min(xs) < 2.0  # gathered along the stay, not spread aft


@needs_node
@needs_node
def test_the_cutter_is_drawn_from_her_file(tmp_path):
    """Package 32b: the viewer needs no art for a new hull. The cutter's gaff mainsail's
    boom overhangs the counter, her jib runs to the running bowsprit's end and her three
    yards hang on the one mast, every figure from the file's parts."""
    ship = make_ship(CUTTER)
    for sid in ship.groups["plain sail"]:
        ship.sails[sid].state = SailState.SET
    data = ship_state(ship)
    got = run_js(
        tmp_path,
        data,
        "const sk = P.buildSkeleton(d.graph, d.snap);"
        "const spars = {}; sk.figures.filter(x => x.kind === 'spar')"
        ".forEach(x => spars[x.id] = x.pts);"
        "const sails = {}; sk.figures.filter(x => x.kind === 'sail')"
        ".forEach(x => sails[x.id] = x.corners);"
        "return {spars: spars, sails: sails, hull: sk.hull};",
    )
    stern = -got["hull"]["length_waterline_m"] / 2.0
    boom = got["spars"]["main.boom"]
    assert boom[1][0] < stern  # the boom's end abaft the sternpost
    assert got["sails"]["main.sail"][2][0] < stern  # and the mainsail's clew with it
    bowsprit = got["spars"]["bowsprit"]
    tip = bowsprit[1]
    assert tip[0] > got["hull"]["length_waterline_m"] / 2.0 + 8.0  # a long bowsprit
    tack = got["sails"]["jib"][0]
    assert abs(tack[0] - tip[0]) < 1.5 and abs(tack[2] - tip[2]) < 1.5  # the jib's tack at its end
    yards = {
        sid: got["spars"][sid] for sid in ("square_sail.yard", "topsail.yard", "topgallant.yard")
    }
    heights = [(y[0][2] + y[1][2]) / 2.0 for y in yards.values()]
    assert heights == sorted(heights)  # square sail, topsail, topgallant, in order aloft
    assert len({round((y[0][0] + y[1][0]) / 2.0, 0) for y in yards.values()}) <= 2  # one mast


@needs_node
def test_the_brigs_staysails_are_drawn_between_her_masts(tmp_path):
    """Package 32b: the brig's main staysail, main topmast staysail and main topgallant
    staysail hang on stays from the main mast's heads to the fore mast, between the masts,
    and the viewer cuts none of them at a mast it does not cross."""
    ship = make_ship(BRIG)
    for sid in ("main.staysail", "main.topmast_staysail", "main.topgallant_staysail"):
        ship.sails[sid].state = SailState.SET
    data = ship_state(ship)
    got = run_js(
        tmp_path,
        data,
        "const sk = P.buildSkeleton(d.graph, d.snap);"
        "const out = {}; sk.figures.filter(x => x.kind === 'sail')"
        ".forEach(x => out[x.id] = x.corners);"
        "const spars = {}; sk.figures.filter(x => x.kind === 'spar')"
        ".forEach(x => spars[x.id] = x.pts);"
        "return {sails: out, spars: spars};",
    )
    fore_x = got["spars"]["fore.mast"][0][0]
    main_x = got["spars"]["main.mast"][0][0]
    for sid in ("main.staysail", "main.topmast_staysail", "main.topgallant_staysail"):
        corners = got["sails"][sid]
        assert corners, sid
        for p in corners:
            assert main_x - 1.0 <= p[0] <= fore_x + 1.0, (sid, p)
    heights = [
        got["sails"][sid][1][2]
        for sid in ("main.staysail", "main.topmast_staysail", "main.topgallant_staysail")
    ]
    assert heights == sorted(heights)  # each head above the last


def test_a_wreck_cleared_away_is_not_drawn(tmp_path):
    """Package 30b: the snapshot calls a spar carried away whose wreck has been cleared
    `cleared` (on deck or over the side); the viewer draws it, and what stood on it, no
    more than a spar sent down."""
    ship = make_ship(SCHOONER)
    boom = ship.spars["fore.topmast.studdingsail_boom.larboard"]
    boom.wrecked = boom.sent_down = True
    data = ship_state(ship)
    for s in data["snap"]["spars"]:
        if s["id"] == boom.id:
            s["state"] = "cleared"
    got = run_js(
        tmp_path,
        data,
        "return P.buildSkeleton(d.graph, d.snap).figures.filter(x => x.kind === 'spar')"
        ".map(x => x.id);",
    )
    assert boom.id not in got and "fore.topmast.studdingsail_boom.starboard" in got
    assert queries._spar_state(boom) == "cleared"


# ---------------------------------------------------------------------------
# Package 37n: the square sail from its file, and the yards at their hoist
# ---------------------------------------------------------------------------

SQUARE = (
    "const sk = P.buildSkeleton(d.graph, d.snap);"
    "const sails = {}; sk.figures.filter(x => x.kind === 'sail' && x.cls === 'square')"
    ".forEach(x => sails[x.id] = x.corners);"
    "const yards = {}; sk.figures.filter(x => x.kind === 'spar' && x.cls === 'yard')"
    ".forEach(x => yards[x.id] = {z: (x.pts[0][2] + x.pts[1][2]) / 2, hoist: x.hoist,"
    " state: x.state});"
    "const masts = {}; sk.figures.filter(x => x.kind === 'spar' && x.cls.endsWith('mast'))"
    ".forEach(x => masts[x.id] = {pts: x.pts, state: x.state});"
    "return {sails: sails, yards: yards, masts: masts, bounds: P.project(sk, 1.2, 0).bounds};"
)


def span(p, q) -> float:
    return math.hypot(q[0] - p[0], q[1] - p[1])


def quad_area(c) -> float:
    """A square sail's area from its corners: a trapezoid, the mean of head and foot by the
    depth between them (the yards braced square, so the depth is the heights')."""
    head, foot = span(c[0], c[1]), span(c[3], c[2])
    return (head + foot) / 2.0 * (c[0][2] - c[3][2])


def slant_area(c) -> float:
    """The same for a sail under the bowsprit (Ext §6.2, risk 9), whose foot lies far abaft its
    head: the mean of head and foot by the slant from the middle of the one to the other's, along
    which the sail lies. A spritsail, hanging straight down, has the same area either way."""
    head, foot = span(c[0], c[1]), span(c[3], c[2])
    mid_head = [(p + q) / 2.0 for p, q in zip(c[0], c[1], strict=True)]
    mid_foot = [(p + q) / 2.0 for p, q in zip(c[3], c[2], strict=True)]
    return (head + foot) / 2.0 * math.dist(mid_head, mid_foot)


def all_square(path: str, state: SailState = SailState.SET):
    ship = make_ship(path)
    for s in ship.sails.values():
        if s.cls == "square":
            s.state = state
    return ship


@needs_node
@pytest.mark.parametrize("path", [FRIGATE, SCHOONER, CUTTER, BRIG, SIXTY_FOUR, RAZEE])
def test_every_square_sail_is_drawn_to_its_files_area_between_its_yards(tmp_path, path):
    """Set, braced square, every square sail's drawn area is the file's within a twentieth,
    its head within its yard and at the yard's height, and a sail with a yard below it
    reaches that yard: no sail falls short of the one below or overlaps it (the viewer drew
    a course a tenth short and a topgallant a sixth too deep). A sail under the bowsprit by the
    slant between its yards (`slant_area`), every other by the heights."""
    ship = all_square(path)
    for s in ship.spars.values():
        if s.is_yard:
            s.brace_angle = 0.0
    got = run_js(tmp_path, ship_state(ship), SQUARE)
    graph = queries.ship_graph(ship)
    yards = {s["id"]: s for s in graph["spars"]}
    for sail in graph["sails"]:
        if sail["class"] != "square":
            continue
        c = got["sails"][sail["id"]]
        yard = yards[sail["roles"]["yard"]]
        area = slant_area(c) if yard["parent"] in ("bowsprit", "jib_boom") else quad_area(c)
        assert area == pytest.approx(sail["area_m2"], rel=0.05), sail["id"]
        assert span(c[0], c[1]) <= yard["length_m"] + 1e-6
        assert c[0][2] == pytest.approx(got["yards"][yard["id"]]["z"])
    pairs = (
        ("fore.topgallant", "fore.topsail.yard"),
        ("main.royal", "main.topgallant.yard"),
        ("topgallant", "topsail.yard"),
        ("topsail", "square_sail.yard"),
        ("sprit_topsail", "spritsail.yard"),
    )
    for sail, below in pairs:
        if sail in got["sails"] and below in got["yards"]:
            assert got["sails"][sail][3][2] == pytest.approx(got["yards"][below]["z"]), sail


@needs_node
def test_a_sail_on_a_raked_mast_keeps_the_heights_between_its_yards(tmp_path):
    """The slant between two yards is a sprit topsail's alone (Ext §6.2, risk 9), keyed on a yard
    under the bowsprit. A mast raked far enough to tell the two apart (half a radian, the slant
    a seventh over the heights) cuts its upper sails by the heights as ever: each drawn to its
    file's area by the heights within a twentieth, which the slant's cut would leave an eighth
    short."""
    ship = all_square(FRIGATE)
    for s in ship.spars.values():
        if s.is_yard:
            s.brace_angle = 0.0
    data = ship_state(ship)
    next(s for s in data["graph"]["spars"] if s["id"] == "fore.mast")["rake"] = 0.5
    got = run_js(tmp_path, data, SQUARE)
    sails = {s["id"]: s for s in data["graph"]["sails"]}
    for sid in ("fore.topgallant", "fore.royal"):
        c = got["sails"][sid]
        assert quad_area(c) == pytest.approx(sails[sid]["area_m2"], rel=0.05), sid
        assert slant_area(c) > 1.1 * quad_area(c), sid  # the two readings are told apart here


@needs_node
def test_the_cutters_square_sail_is_its_files_twenty_seven_feet_deep(tmp_path):
    """The owner's note 6: the cutter's square sail is Steel's 'Sloop's square-sail, or
    cross-jack', 27 ft deep and nine-tenths of its 46 ft yard broad (tools/gen_ships.py, as
    its note in the file says); the viewer drew it 24 ft deep and the yard's whole breadth.
    The generator's figures were right: the fault was the viewer's."""
    ship = all_square(CUTTER)
    got = run_js(tmp_path, ship_state(ship), SQUARE)
    c = got["sails"]["square_sail"]
    feet = 0.3048
    assert (c[0][2] - c[3][2]) / feet == pytest.approx(27.0, abs=0.5)
    assert span(c[0], c[1]) == pytest.approx(0.9 * ship.spars["square_sail.yard"].length_m)
    assert "27 ft deep" in (ROOT / CUTTER).read_text()


@needs_node
@pytest.mark.parametrize("path", [FRIGATE, CUTTER])
def test_a_yard_is_drawn_at_its_hoist(tmp_path, path):
    """A topsail yard stands at the file's height with its sail set, on the cap of the
    mast below with its sail furled, halfway while its halyards are hoisted, and down by
    its reef's depth when reefed; a lower yard never moves; the view's scale is the same
    whatever the hoists."""
    sail, yard, lower_mast, lower = {
        FRIGATE: ("fore.topsail", "fore.topsail.yard", "fore.mast", "fore.yard"),
        CUTTER: ("topsail", "topsail.yard", "main.mast", "square_sail.yard"),
    }[path]
    base = make_ship(path)
    file_z = base.hull.spec.deck_height_m + base.spars[yard].height_m
    out = {}
    for case in ("set", "furled", "hoisting", "reefed"):
        ship = all_square(path, SailState.FURLED if case == "furled" else SailState.SET)
        if case == "hoisting":
            ship.sails[sail].state = SailState.SHEETED
        if case == "reefed":
            ship.sails[sail].reefs = 1
        data = ship_state(ship)
        if case == "hoisting":
            data["snap"]["evolutions_in_progress"] = [
                {"id": "set_square", "subject": sail, "step": "hoist", "waiting": False}
            ]
        out[case] = run_js(tmp_path, data, SQUARE)
    lower_head = max(p[2] for p in out["set"]["masts"][lower_mast]["pts"])
    assert out["set"]["yards"][yard] == {"z": pytest.approx(file_z), "hoist": 1, "state": "sound"}
    down = out["furled"]["yards"][yard]
    assert down["hoist"] == 0 and down["z"] == pytest.approx(lower_head + 0.3)
    half = out["hoisting"]["yards"][yard]
    assert half["hoist"] == 0.5 and half["z"] == pytest.approx((down["z"] + file_z) / 2)
    reefed = out["reefed"]["yards"][yard]["z"]
    assert down["z"] < reefed < file_z - 0.5
    for case in out.values():
        assert case["yards"][lower]["z"] == pytest.approx(out["set"]["yards"][lower]["z"])
        for k in ("minX", "maxX", "minY", "maxY"):
            assert case["bounds"][k] == pytest.approx(out["set"]["bounds"][k], abs=1e-6)


@needs_node
def test_struck_topmasts_are_housed_with_their_yards_on_the_caps(tmp_path):
    """Topmasts struck (strike_topmasts.yaml: the topgallant masts sent down first, the
    topsail yards "lowered on the caps", the topmasts sent down): the topmast is drawn
    housed, its head just above the lower cap, the topsail yard on that cap with its sail
    furled on it; the topgallant masts and yards sent down on deck are not drawn."""
    ship = all_square(FRIGATE, SailState.FURLED)
    upper = ("topmast", "topgallant_mast", "royal_mast")
    for s in ship.spars.values():
        if s.cls in upper or (s.is_yard and s.parent and ship.spars[s.parent].cls in upper):
            s.sent_down = True
    got = run_js(tmp_path, ship_state(ship), SQUARE)
    lower_head = max(p[2] for p in got["masts"]["fore.mast"]["pts"])
    topmast = got["masts"]["fore.topmast"]
    assert topmast["state"] == "struck"
    assert max(p[2] for p in topmast["pts"]) == pytest.approx(lower_head + 0.6)
    yard = got["yards"]["fore.topsail.yard"]
    assert yard["state"] == "struck" and yard["z"] == pytest.approx(lower_head + 0.3)
    assert "fore.topsail" in got["sails"]  # furled on its yard on the cap
    assert "fore.topgallant_mast" not in got["masts"]
    assert "fore.topgallant.yard" not in got["yards"] and "fore.topgallant" not in got["sails"]


# ---------------------------------------------------------------------------
# Package 57: the lug on its side, the draw order by the aspect, the brace shown, the
# flying sail sent down, Steel's four-sided staysails (the owner's notes of the Eclair's
# first cruise, 2026-10-17; the lead's finding of 18:29)
# ---------------------------------------------------------------------------


def lugger_by_the_wind(tack: str, sheet_deg: float = 20.0, topsails: bool = True) -> dict:
    """The lugger's lugs (and lug topsails) set on the lee side of `tack`, sheeted
    `sheet_deg` off the centreline: the graph and snapshot."""
    ship = make_ship(LUGGER)
    lee = "larboard" if tack == "starboard" else "starboard"
    ids = ["fore.lug", "main.lug", "mizen.lug"]
    if topsails:
        ids += ["fore.topsail", "main.topsail"]
    for sid in ids:
        sail = ship.sails[sid]
        sail.state = SailState.SET
        sail.sheet_angle = math.radians(sheet_deg)
        if sail.dipping:
            sail.lug_side = lee
    awa = math.radians(50.0) * (1.0 if tack == "starboard" else -1.0)
    return ship_state(ship, awa=awa, tack=tack)


LUG_FIGURES = """
    const sk = P.buildSkeleton(d.graph, d.snap);
    const fig = id => sk.figures.filter(f => f.id === id);
    const out = {};
    ['fore', 'main'].forEach(n => {
      const y = sk.spars[n + '.lug_yard'];
      const m = sk.spars[n + '.mast'];
      const pieces = fig(n + '.lug');
      const ts = fig(n + '.topsail');
      out[n] = {
        throat: y.a, peak: y.b, mx: m.xAt(y.centre[2]),
        pieces: pieces.map(f => [f.piece || '', f.centre]),
        corners: pieces[0].corners,
        topsail: ts.length ? ts[0].corners : null,
      };
    });
    return out;
"""


@needs_node
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_the_lugs_are_drawn_to_leeward_slung_a_third_from_their_fore_ends(tmp_path, tack):
    got = run_js(tmp_path, lugger_by_the_wind(tack), LUG_FIGURES)
    lee = -1.0 if tack == "starboard" else 1.0  # +1 starboard
    for name in ("fore", "main"):
        g = got[name]
        throat, peak, mx = g["throat"], g["peak"], g["mx"]
        # slung a third from the fore end: a third of the yard before the mast, two thirds
        # abaft it (Forfait pp. 5 to 6; the owner's confirmation of 2026-10-17)
        forward, abaft = throat[0] - mx, mx - peak[0]
        assert forward > 0.0 and abaft > 0.0, name
        assert abaft / forward == pytest.approx(2.0, rel=0.15), name
        # the yard's after end and the clew to leeward, the fore end nearer the centreline
        clew = g["corners"][2]
        assert peak[1] * lee > 0.5 and clew[1] * lee > 0.5, name
        assert throat[1] * lee < peak[1] * lee, name
        # cut at the mast: the part abaft it, the larger, lies to leeward
        pieces = dict(g["pieces"])
        assert set(pieces) == {"forward", "abaft"}, name
        assert pieces["abaft"][1] * lee > 0.0, name
        # the lug topsail lies with it, its clew at the lower lug's peak
        ts = g["topsail"]
        assert ts is not None and ts[2][1] * lee > 0.0, name
        assert ts[2] == pytest.approx(peak, abs=1e-6), name


@needs_node
def test_a_lug_running_is_an_offset_square_two_thirds_to_one_side(tmp_path):
    got = run_js(tmp_path, lugger_by_the_wind("starboard", sheet_deg=85.0), LUG_FIGURES)
    throat, peak = got["main"]["throat"], got["main"]["peak"]
    # nearly square across the ship, two thirds of the yard to leeward of the mast
    assert peak[1] < 0.0 < throat[1]
    assert abs(peak[1]) == pytest.approx(2.0 * abs(throat[1]), rel=0.25)


LUGS_RAKED = """
    const sk = P.buildSkeleton(d.graph, d.snap);
    const deck = d.graph.hull.deck_height_m;
    const out = {};
    ['fore', 'main', 'mizen'].forEach(n => {
      const y = sk.spars[n + '.lug_yard'], m = sk.spars[n + '.mast'];
      out[n] = {corners: sk.figures.filter(f => f.id === n + '.lug')[0].corners, sling: y.centre,
                run: m.xAt(y.centre[2] + 1) - m.xAt(y.centre[2]), foot: m.xAt(deck),
                top: m.xAt(y.centre[2])};
    });
    return out;
"""


@needs_node
@pytest.mark.parametrize("sheet_rad", [0.56, 1.3])
@pytest.mark.parametrize("hand", ["good hand", "bad hand"])
def test_the_lugs_on_the_good_hand_swing_about_their_raked_masts(tmp_path, hand, sheet_rad):
    """Package 90 (V-l, the owner's ruling of 2026-12-05): swung about its slings' upright, a lug's
    cloth below them swung to windward through a raked mast, which stands forward of that upright
    there. The lugger's lugs on the starboard tack, their masts raked 1.6, 4.8 and 9.5 degrees: on
    the good hand, the yard to leeward, each cut swings whole about its mast's raked line through
    its slings, each corner where that swing puts it, and the mast's line runs beside the plane of
    its tack, throat and peak, to windward of it as far at the deck as at the slings. On the bad
    hand, the yard to windward, each swings about its slings' upright as before, each corner as
    high as the file has it. As at 5aac478 the good hand swung about the upright too, and the
    mast's line at the deck stood to leeward of that plane: the fore's, the main's and the mizen's
    by 0.06, 0.67 and 0.73 m at 0.56 rad, and 0.35, 1.44 and 1.55 m at 1.3 rad."""
    tack = "starboard"
    lee = _lee(tack)
    data = lugger_by_the_wind(tack, math.degrees(sheet_rad), topsails=False)
    good = hand == "good hand"
    if not good:
        for s in data["snap"]["sails"]:
            if s["id"] in ("fore.lug", "main.lug"):
                s["lug_side"] = tack
    got = run_js(tmp_path, data, LUGS_RAKED)
    deck = data["graph"]["hull"]["deck_height_m"]
    a = sheet_rad
    for name in ("fore", "main", "mizen") if good else ("fore", "main"):
        g = got[name]
        assert g["run"] < -0.02, name  # raked aft
        cut = next(s for s in data["graph"]["sails"] if s["id"] == name + ".lug")["corners_m"]
        sx = cut[1][0] + (cut[2][0] - cut[1][0]) / 3.0
        drawn = [g["corners"][i] for i in (3, 0, 1, 2)]  # tack, throat, peak, clew
        sling = g["sling"]
        for p, q in zip(drawn, cut, strict=True):
            if good:
                want = _about_the_mast(q, sx, deck, sling, g["run"], -lee * a)
            else:
                dx = q[0] - sx
                want = [sling[0] + dx * math.cos(a), sling[1] + lee * dx * math.sin(a), deck + q[1]]
            assert p == pytest.approx(want, abs=1e-6), name
        if good:
            ends = [[g["foot"], 0.0, deck], [g["top"], 0.0, sling[2]]]
            side = _mast_beside_the_cloth(drawn, lee, ends)
            assert side[0] == pytest.approx(side[1], abs=1e-9) and side[0] < 0.0, name


@needs_node
def test_a_lowered_lug_lies_on_deck_and_a_sent_down_topsail_is_not_drawn(tmp_path):
    data = lugger_by_the_wind("starboard", topsails=False)
    for s in data["snap"]["sails"]:
        if s["id"] == "main.lug":
            s["state"] = "in_the_gear"
    got = run_js(
        tmp_path,
        data,
        """
        const sk = P.buildSkeleton(d.graph, d.snap);
        const ids = sk.figures.filter(f => f.kind === 'sail').map(f => f.id);
        const ty = sk.figures.filter(f => f.id === 'main.topsail.lug_yard')[0];
        return {ids: ids, yard: sk.spars['main.lug_yard'].a, ty: ty.pts[0], tys: ty.state};
        """,
    )
    deck = data["graph"]["hull"]["deck_height_m"]
    assert "main.lug" in got["ids"] and "main.topsail" not in got["ids"]
    assert got["yard"][2] < deck + 1.0  # the lug lowered on deck with its yard
    assert got["ty"][2] < deck + 1.0 and got["tys"] == "sent_down_flying"


FIGURE_ORDER = """
    const sk = P.buildSkeleton(d.graph, d.snap);
    const out = {};
    [[0, 'ahead'], [Math.PI, 'astern']].forEach(([f, k]) => {
      out[k] = P.project(sk, f, 0).figures.map(x => x.id + (x.piece ? ':' + x.piece : ''));
    });
    return out;
"""


@needs_node
@pytest.mark.parametrize("path", [FRIGATE, BRIG])
def test_from_ahead_the_sail_hides_its_mast_and_from_astern_the_mast_hides_the_sail(tmp_path, path):
    ship = make_ship(path)
    for sid in ship.groups["plain sail"]:
        ship.sails[sid].state = SailState.SET
    got = run_js(tmp_path, ship_state(ship), FIGURE_ORDER)
    ahead, astern = got["ahead"], got["astern"]
    for sail, mast in (
        ("main.topsail", "main.topmast"),
        ("main.course", "main.mast"),
        ("fore.topgallant", "fore.topgallant_mast"),
        ("fore.topsail", "fore.topmast"),
    ):
        # painted later is nearer: from ahead the sail, from astern the mast
        assert ahead.index(sail) > ahead.index(mast), (sail, "ahead")
        assert astern.index(mast) > astern.index(sail), (sail, "astern")


@needs_node
def test_from_ahead_a_lugs_fore_third_hides_its_mast_and_from_astern_the_mast_the_rest(
    tmp_path,
):
    got = run_js(tmp_path, lugger_by_the_wind("starboard"), FIGURE_ORDER)
    ahead, astern = got["ahead"], got["astern"]
    assert ahead.index("main.lug:forward") > ahead.index("main.mast")
    assert ahead.index("main.mast") > ahead.index("main.lug:abaft")
    assert astern.index("main.lug:abaft") > astern.index("main.mast")
    assert astern.index("main.mast") > astern.index("main.lug:forward")


@needs_node
@pytest.mark.parametrize("brace_deg", [0.0, 30.0, 60.0])
def test_the_yards_brace_is_shown_from_the_beam(tmp_path, brace_deg):
    """The lead's finding of 18:29: a yard braced sharp up shows its breadth from the beam,
    a square yard is seen end on; the drawing is the yard's brace, foreshortened."""
    ship = make_ship(FRIGATE)
    yard = ship.spars["main.topsail.yard"]
    yard.brace_angle = math.radians(brace_deg)
    got = run_js(
        tmp_path,
        ship_state(ship),
        """
        const sk = P.buildSkeleton(d.graph, d.snap);
        const sc = P.project(sk, Math.PI / 2, 0);
        const y = sc.figures.filter(f => f.id === 'main.topsail.yard')[0];
        return Math.abs(y.pts[1].x - y.pts[0].x);
        """,
    )
    assert got == pytest.approx(yard.length_m * math.sin(math.radians(brace_deg)), abs=0.05)


@needs_node
def test_a_royal_sent_down_is_not_drawn_and_its_yard_lies_on_deck(tmp_path):
    ship = make_ship(FRIGATE)
    for sid in ship.groups["plain sail"]:
        ship.sails[sid].state = SailState.SET
    assert ship.sails["main.royal"].sent_down  # set flying: on deck until swayed up
    got = run_js(
        tmp_path,
        ship_state(ship),
        """
        const sk = P.buildSkeleton(d.graph, d.snap);
        const ids = sk.figures.filter(f => f.kind === 'sail').map(f => f.id);
        const y = sk.figures.filter(f => f.id === 'main.royal.yard')[0];
        const braces = sk.figures.filter(f => f.kind === 'line' && f.of === 'main.royal.yard');
        return {ids: ids, z: y.pts[0][2], dz: y.pts[1][2] - y.pts[0][2], braces: braces.length};
        """,
    )
    assert "main.royal" not in got["ids"] and "main.topgallant" in got["ids"]
    assert got["z"] < 3.0 and abs(got["dz"]) < 1e-6  # on deck, fore and aft
    assert got["braces"] == 0


@needs_node
def test_steels_staysails_are_drawn_from_their_cut(tmp_path):
    ship = make_ship(FRIGATE)
    for sid in ("main.topmast_staysail", "main.staysail", "mizzen.staysail"):
        ship.sails[sid].state = SailState.SET
    graph = {s["id"]: s for s in queries.ship_graph(ship)["sails"]}
    assert len(graph["main.topmast_staysail"]["corners_m"]) == 4  # Steel: quadrilateral
    assert len(graph["mizzen.staysail"]["corners_m"]) == 4
    assert len(graph["main.staysail"]["corners_m"]) == 3  # Steel: triangular
    got = run_js(
        tmp_path,
        ship_state(ship),
        """
        const sk = P.buildSkeleton(d.graph, d.snap);
        const out = {};
        sk.figures.filter(f => f.kind === 'sail').forEach(f => {
          (out[f.id] = out[f.id] || []).push(f.path.length);
        });
        return out;
        """,
    )
    # the four-sided sail's outline has a side more than the triangle's (whole or cut at a
    # mast, its pieces flattened)
    assert sum(got["main.topmast_staysail"]) >= 5
    assert got["mizzen.staysail"] and got["main.staysail"]


# ---------------------------------------------------------------------------
# Package 75 (B5.1, docs/design/Build-Ships.md §6): the hull drawn from her profile
# ---------------------------------------------------------------------------


def graph_of(path: str) -> dict:
    return queries.ship_graph(make_ship(path))


# A hull with a profile is drawn on the stations the server serves (B5.6: "served"), or, where
# a graph serves none, on B5.1's stations worked from the profile alone ("profile")
BUILDERS = ["served", "profile"]
# B5.1's stations on the pilot's two files, where they were built and pinned; the eight are served
# from the day they carry a profile, and that builder is kept for a graph that serves none
DRAWN_BY = [(p, "served") for p in PROFILED] + [(p, "profile") for p in PILOT]


def hull_of(path: str, builder: str = "served") -> dict:
    hull = graph_of(path)["hull"]
    if builder == "profile":
        del hull["stations"]
    return hull


# Each builder's stations as {x, pts: [[z, hb], ...]}, low to high: B5.1's, at one x each; B5.6's
# cut at the drawn depth, the stern's and the stem's closures with them, each point [z, hb, x]
# (a closure's x follows its line up).
STATIONS = """
    function stationsOf(hull) {
      if (!hull.stations) return P.profileHull(hull.profile).stations;
      const H = P.formHull(hull);
      return [H.aft].concat(H.mid, [H.fore])
        .map(s => ({x: s.x, pts: s.pts.map(p => [p[1], p[2], p[0]])}));
    }
"""


def todays_lens(hull: dict) -> list[dict]:
    """The hull as the viewer drew every hull before package 75 (`hullFigures`' lens), worked
    here from the same figures, so that a graph with no profile is drawn as it was."""
    length, beam = hull["length_waterline_m"], hull["beam_m"]
    freeboard = hull["deck_height_m"] or 1.5
    stern_x, bow_x = -length / 2 - 0.02 * length, length / 2 + 0.06 * length
    n = 14
    stbd, larb, stbd_low, larb_low = [], [], [], []
    for i in range(n + 1):
        t = -1 + 2 * i / n
        x = stern_x + (t + 1) / 2 * (bow_x - stern_x)
        half = 0.0 if i == n else beam / 2 * (1 - abs(t) ** 2.2) ** 0.55
        if i == 0:
            half = beam * 0.28
        z = freeboard * (1 + 0.12 * t * t + 0.1 * t)
        stbd.append([x, half, z])
        larb.append([x, -half, z])
        stbd_low.append([x, half * 0.92, -0.8])
        larb_low.append([x, -half * 0.92, -0.8])
    return [
        {"part": "deck", "pts": stbd + larb[::-1]},
        {"part": "side", "side": "starboard", "pts": stbd + stbd_low[::-1]},
        {"part": "side", "side": "larboard", "pts": larb + larb_low[::-1]},
        {"part": "transom", "pts": [stbd[0], larb[0], larb_low[0], stbd_low[0]]},
    ]


def inside_or_on(pt, poly, tol=1e-3) -> bool:
    """Whether (x, z) lies inside a closed polygon of (x, z) points, or within `tol` of it."""
    x, z = pt
    inside = False
    for i in range(len(poly)):
        (x0, z0), (x1, z1) = poly[i - 1], poly[i]
        if (z0 > z) != (z1 > z) and x < x0 + (x1 - x0) * (z - z0) / (z1 - z0):
            inside = not inside
        dx, dz = x1 - x0, z1 - z0
        length2 = dx * dx + dz * dz
        t = 0.0 if length2 == 0 else max(0.0, min(1.0, ((x - x0) * dx + (z - z0) * dz) / length2))
        if math.hypot(x - (x0 + t * dx), z - (z0 + t * dz)) <= tol:
            return True
    return inside


@needs_node
@pytest.mark.parametrize(("path", "builder"), DRAWN_BY)
def test_the_sides_top_runs_through_every_rail_point_and_the_head_rule(tmp_path, path, builder):
    """The top of the drawn side passes through every point of `rail_m` within a millimetre;
    forward of the rail's end, where it ends abaft the stem head, it runs straight to the stem head
    (the head rule), and the stem head is the side's foremost top. Each station's top is a corner
    of the side's strips.

    Package 90, the xebec (the lead's nudge 178, item 3): a stem head standing over the rail's
    end at its own x, a post, is the head rule upright. The two cannot both be tops at one x: the
    stem head is the top there, and the rail's end lies on the side's fore edge under it, the
    stem's face, within a millimetre. Her stem head stands 0.15 m over her rail at x +16.27, the
    post with a knob her plan shows. A stem head forgotten, the stem's top under the rail's end, is
    no post, and the rail's end, no top there, fails as before (measured on her file, its stem
    head's point taken away)."""
    hull = hull_of(path, builder)
    profile = hull["profile"]
    got = run_js(
        tmp_path,
        {"hull": hull},
        """
        const tops = d.hull.stations
          ? P.formHull(d.hull).stations.map(s => [s.top[0], s.top[1]])
          : P.profileHull(d.hull.profile).stations.map(s => [s.x, s.pts[s.pts.length - 1][0]]);
        const fore = d.hull.stations
          ? P.formHull(d.hull).fore.pts.map(p => [p[0], p[1]])
          : (s => s.pts.map(p => [s.x, p[0]]))(P.profileHull(d.hull.profile).stations.slice(-1)[0]);
        const corners = new Set();
        P.hullFigures(d.hull).filter(f => f.part === 'side').forEach(f => f.pts.forEach(p => {
          corners.add(p[0].toFixed(6) + ',' + p[2].toFixed(6));
        }));
        return {
          tops: tops.map(t => [t[0], t[1], corners.has(t[0].toFixed(6) + ',' + t[1].toFixed(6))]),
          fore: fore,
        };
        """,
    )
    tops = got["tops"]
    assert all(on for _x, _z, on in tops)
    (rx, rz), (hx, hz) = profile["rail_m"][-1], profile["stem_m"][-1]
    post = abs(hx - rx) < 1e-6 and hz > rz + 0.001
    for x, z in profile["rail_m"][:-1] if post else profile["rail_m"]:
        assert [t for t in tops if abs(t[0] - x) < 1e-6 and abs(t[1] - z) <= 0.001], x
    if post:  # the rail's end on the stem's face, the fore edge's segment that spans its height
        fore = got["fore"]
        at = [
            a[0] + (b[0] - a[0]) * (rz - a[1]) / (b[1] - a[1])
            for a, b in zip(fore, fore[1:], strict=False)
            if a[1] <= rz <= b[1] and b[1] > a[1]
        ]
        assert at and at[0] == pytest.approx(rx, abs=0.001)
    assert hx >= rx  # her rail ends at the stem head (the schooners') or abaft it, at a bulkhead
    for x, z, _on in tops:
        if x > rx:
            assert z == pytest.approx(rz + (hz - rz) * (x - rx) / (hx - rx), abs=0.001), x
        elif post and abs(x - rx) < 1e-6:
            assert z == pytest.approx(hz, abs=0.001), x  # the post's top, the stem head
        elif x >= profile["rail_m"][0][0]:
            assert z == pytest.approx(interp(profile["rail_m"], x), abs=0.001), x
    assert max(x for x, _z, _on in tops) == pytest.approx(hx, abs=1e-6)


@needs_node
@pytest.mark.parametrize(
    ("path", "builder"), [d for d in DRAWN_BY if d[0] not in (LUGGER, BILANDER, *TARTANES)]
)
def test_the_transom_runs_from_the_knuckle_to_the_taffrail(tmp_path, path, builder):
    """Every stern with a transom; the lugger's, the bilander's and the tartane's are round
    (`RIGHTLY_WITHOUT`)."""
    hull = hull_of(path, builder)
    profile = hull["profile"]
    got = run_js(
        tmp_path,
        {"hull": hull},
        "return P.hullFigures(d.hull).filter(f => f.part === 'transom').map(f => f.pts);",
    )
    pts = [p for face in got for p in face]
    top = max(pts, key=lambda p: p[2])
    taffrail = profile["stern_m"][-1]  # the rail's after end but on the cutter, 0.28 m abaft it
    assert top[0] == pytest.approx(taffrail[0], abs=0.001)
    assert top[2] == pytest.approx(taffrail[1], abs=0.001)
    knuckle = profile["form"]["stern"]["knuckle_z_m"]
    assert min(p[2] for p in pts) == pytest.approx(knuckle, abs=0.001)
    # across the stern, alike on both sides
    widest = max(p[1] for p in pts)
    assert widest > 0.5 and min(p[1] for p in pts) == pytest.approx(-widest, abs=1e-9)


@needs_node
@pytest.mark.parametrize(("path", "builder"), DRAWN_BY)
def test_each_deck_is_drawn_at_its_points_over_its_extent(tmp_path, path, builder):
    """Each deck at its own heights over its extent: on B5.1's stations inside the rail, at
    0.95 of its half-breadth or less; on the served ones (B5.6, §6) at 0.95 of the drawn side's
    half-breadth at the deck's height (freesail/ship/form.py's, within 5 mm: the stations are
    served to the millimetre). Abaft and forward of her regular stations, among the end stations,
    the strips stand on those stations' own heights where form.py's `half_breadth_at` runs straight
    to the stern's or the stem's line (the smack's after deck end at x -6.19, 0.56 m against 0.46
    m): there the deck is held to the strips, within the beam."""
    hull = hull_of(path, builder)
    profile = hull["profile"]
    spec = make_ship(path).hull.spec
    rail_hb = [(p[0], p[2]) for p in profile["breadth_m"]]
    regular = [b[0] for b in profile["breadth_m"]] + [s[0] for s in profile.get("sections_m", [])]
    regular += [b[0] for b in profile.get("breadth_line_m", [])]
    got = run_js(
        tmp_path,
        {"hull": hull},
        "return P.hullFigures(d.hull).filter(f => f.part === 'deck').map(f => [f.deck, f.pts]);",
    )
    assert {word for word, _pts in got} == set(profile["decks_m"])
    for word, pts in got:
        line = profile["decks_m"][word]
        for x, y, z in pts:
            assert line[0][0] - 1e-6 <= x <= line[-1][0] + 1e-6, (word, x)
            assert z == pytest.approx(interp(line, x), abs=0.001), (word, x)
            if builder == "profile":
                assert abs(y) <= 0.95 * interp(rail_hb, x) + 0.001, (word, x)  # inside the rail
            elif min(regular) <= x <= max(regular):
                side = form.half_breadth_at(spec, x, z)
                assert abs(y) == pytest.approx(0.95 * side, abs=0.005), (word, x, z)
            else:
                assert abs(y) <= 0.95 * 0.5 * hull["beam_m"], (word, x, z)
    for word, line in profile["decks_m"].items():
        xs = [p[0] for w, pts in got if w == word for p in pts]
        assert min(xs) == pytest.approx(line[0][0], abs=0.001)
        assert max(xs) == pytest.approx(line[-1][0], abs=0.001)


# each spar's two ends, a lower mast drawn in two pieces (its foot and the rest, B5.6) as one
SPARS_DRAWN = """
    const sk = P.buildSkeleton(d.graph, null);
    const out = {};
    sk.figures.filter(f => f.kind === 'spar').forEach(f => {
      out[f.id] = out[f.id] ? [out[f.id][0], f.pts[1]] : f.pts;
    });
    return out;
"""


@needs_node
@pytest.mark.parametrize("path", PROFILED)
def test_a_lower_masts_foot_stands_on_the_drawn_deck_and_its_head_where_it_was(tmp_path, path):
    """The foot on the uppermost deck where the mast's rake line meets it (the 64's main mast
    on her quarterdeck, her fore on her forecastle), the head where the file's height puts it."""
    ship = make_ship(path)
    graph = queries.ship_graph(ship)
    deck = graph["hull"]["deck_height_m"]
    got = run_js(tmp_path, {"graph": graph}, SPARS_DRAWN)
    masts = [s for s in graph["spars"] if s["class"] == "mast"]
    assert masts
    for mast in masts:
        slope = -math.tan(mast["rake"])
        foot, head = got[mast["id"]]
        top = deck + mast["height_m"]
        assert head == pytest.approx([mast["x_m"] + slope * mast["height_m"], 0.0, top])
        assert foot[2] == pytest.approx(deck_at(ship.hull.spec.profile, foot[0]), abs=0.001)
        assert foot[0] == pytest.approx(mast["x_m"] + slope * (foot[2] - deck), abs=1e-6)
        assert foot[1] == 0.0
    if path == SIXTY_FOUR:
        assert got["main.mast"][0][2] == pytest.approx(5.27, abs=0.01)  # her quarterdeck
        assert got["fore.mast"][0][2] == pytest.approx(5.26, abs=0.01)  # her forecastle


# How far forward of B5.1's the end of each file's bowsprit is drawn since B5.3, metres (the 64's
# 36.169 -> 37.173, the razee's 36.154 -> 37.095; their jib-booms' ends with them), and its steeve
# from the stem head, degrees (hers, 27: Indf §3.5 item 9). The eight's measured at the hull step's
# landing: no spar of theirs moved in the file, the heel moved to the stem head (the frigate's
# 30.339 -> 33.283, 16.86 degrees where the 36's bowsprit had stood from its `x_m` on the datum).
# The cutter's, the lugger's and the smack's lie level, their ends' filed heights under the stem
# head (2.10 against 2.81 m, 2.50 against 2.83 m, 1.75 against 2.60 m), rooted at the rail at the
# stem (`LEVEL_ROOT_M`); the smack's end falls 0.17 m short of the old one for it. The
# *Neufchatel*'s measured at her landing (package 75, B2): her heel on her stem head, 2.35 m above
# her water-line, her cap 4.63 m, 19.50 degrees where her file has her steeved about 15 (her sail
# plan draws the bowsprit over the stem about 10 ft above her water, her lines' stem head lower:
# her file's note, Neuf-D §3.7 task 7). The bilander's measured at her landing (package 75, B4): her
# heel on her stem head, 2.65 m above her water-line at x +11.27, her end 6.75 m, 28.99 degrees
# where her file has her steeved about 29 (Chapman 1768 Pl. LXII No. 5, measured: Bil-D §4.2). The
# 74's measured at her step 4 (package 75, B7): her heel on her stem head, 4.87 m above her water at
# x +26.25, her end 12.66 m, 31.76 degrees where her file has her steeved 31.6 (task 7: measured on
# ZAZ1357 and ZAZ1359, Bel-D §4.7). The *Diana*'s measured at her landing (package 90): her heel
# on her rail at her stem, 3.59 m above her water at x +17.31, under her stem head's 5.09 (the
# lower of the two), her end 8.43 m, 32.13 degrees where her file has her steeved 21.5 from her
# stem head's top (Dia-D §4.2): the root 1.50 m under that top steeves the drawn spar 10.6 degrees
# more (for the lead, with `TACK_UP_HER_STAY`). The *Concepción*'s measured at her landing
# (package 90): her heel on her stem head, 7.68 m above her water at x +31.05, under her rail's
# 9.63 there, her end 10.6 m over her deck's height, 31.40 degrees, as the 74's spar x 1.15 (old:
# no row).
BOWSPRIT_DRAWN = {
    SIXTY_FOUR: (1.004, 27.05),
    RAZEE: (0.941, 27.77),
    FRIGATE: (2.944, 16.86),
    BRIG: (2.594, 17.53),
    MERCHANT_BRIG: (2.594, 17.53),
    CUTTER: (0.925, 0.0),
    LUGGER: (0.466, 0.0),
    SMACK: (-0.170, 0.0),
    SCHOONER: (2.833, 19.98),
    PRIVATEER: (2.833, 19.98),
    NEUFCHATEL: (0.555, 19.50),
    BILANDER: (1.270, 28.99),
    SEVENTY_FOUR: (1.235, 31.76),
    DIANA: (2.014, 32.13),
    CONCEPCION: (1.177, 31.40),
    # package 90, the tartane: her éperon, level, rooted at her rail at the stem (`LEVEL_ROOT_M`),
    # measured on her files (2026-11-20)
    TARTANE: (0.902, 0.0),
    COASTGUARD_TARTANE: (0.902, 0.0),
    # package 135 (V-g48, carried fault 86), the xebec: her boomkin laid along her beak as her file
    # has it (`LAID_ON_HER_HEAD`), from x +16.27, 1.60 m up, to +25.78, 2.43 m up, steeved 4.99
    # degrees where her sheet has about 5. Old, package 90's: level, 2.09 m up, her end at +25.82,
    # 0.069 m forward of B5.1's
    XEBEC: (0.029, 4.99),
    MERCHANT_XEBEC: (0.029, 4.99),
    # package 135 (V-g48, carried fault 86), the polacre: through her stem as her file has her
    # (`THROUGH_HER_STEM`), her end at x +20.37 and 4.42 m over the trader's water (4.70 the polacre
    # of war's), steeved 14.90 degrees where her file has 15. Old, package 90's named stand-in: her
    # spar rooted on her stem head at x +12.75, 3.85 m up (4.13), 1.170 m forward of B5.1's, its
    # end at +20.74, 4.08 degrees
    POLACRE: (0.801, 14.90),
    POLACRE_OF_WAR: (0.801, 14.90),
}
# The three whose files' ends give no rise from the stem head (the viewer step for the rig's lines,
# the lead's ruling of 2026-10-31: "rooted at the sheet's height"), metres above her water-line: the
# root as drawn, at the rail at the stem; as it was, at the top of the stem head; and the sheet's.
# The files carry no key for a root, so the rule is the drawn hull's: the cutter's and the smack's
# rails stop under a stem head standing above them, their last point that box's top, and the lugger
# has none. The cutter's sheet gives the spar's centre across the stem head (`pages-zaz6381.md`
# §5.9); the lugger's its upper edge (`pages-zaz6306.md` §5.3); the smack's plate draws no bowsprit,
# and its figure is the notch in the post, a judgement (`pages-chapman-pl59.md`, the ledger).
LEVEL_ROOT_M = {
    CUTTER: (2.44, 2.81, 2.42),
    LUGGER: (2.83, 2.83, 2.79),
    SMACK: (2.22, 2.60, 2.37),
    # package 90, the tartane (measured on her files, 2026-11-20): her éperon's end 2.85 m above her
    # water, under the top of her bow rail at the stem, 3.67; the sheet's height her beak's middle
    # line, level at 2.85 m on Chapman's plate (pages-tartane.md §5.4). Her beak stands under her
    # bow rail, not over it, and the viewer's V3 and V4 (`levelRoot`) root a level spar on a hull
    # with a head on the head's top where that stands under the rail at the stem: her éperon at
    # 2.85, at its own end and its sheet's height (her report §20). Old: the root at the rail,
    # 3.67, 0.82 m above her sheet's
    TARTANE: (2.85, 3.67, 2.85),
    COASTGUARD_TARTANE: (2.85, 3.67, 2.85),
}
# The files whose bowsprit is a boomkin laid along her beak, on the middle line her file gives it
# (`head_spar_m`; package 135, the owner's V-g48, carried fault 86): its heel, its end, metres
# before midships and above her water, and the sheet's steeve, degrees (pages-liebre.md §5.1, about
# 5). Her file's `height_m`, 1.15 over her deck, is what her windage reads and no place of the
# drawn spar's. Old, package 90's rows in `LEVEL_ROOT_M`, both (2.09, 3.70, 2.09): level at her
# beak's tip, 0.49 m over where the spar's heel is and 0.34 m under its end
LAID_ON_HER_HEAD = {
    XEBEC: ((16.27, 1.60), (25.78, 2.43), 5.0),
    MERCHANT_XEBEC: ((16.27, 1.60), (25.78, 2.43), 5.0),
}
# The files whose bowsprit goes through her stem under the stem head, not over it (package 135, the
# owner's V-g48; carried fault 86), and where it leaves her stem's fore face, at its `x_m`, metres
# above her water. The rule is what her file files (`throughStem`): two or more head sails tacked
# along one line, which from the spar's `x_m` reaches by its length its end's height, well under
# the stem head. The spar lies on that line, its heel at her fore mast's fore side; each head stay
# lands at its sail's tack; a bobstay runs from the spar's end to the beak's point
THROUGH_HER_STEM = {POLACRE: 2.3605, POLACRE_OF_WAR: 2.6405}
# The files whose bowsprit rises and is one piece, with no jib-boom: each head
# sail cut from her file's corners and tacked on the bowsprit, no farther out than its drawn end
# (package 90, the polacre, the lead's nudge 182: a rule, held to that geometry by the level-root
# test; the rows the ship's builder's). The polacre's two files (measured on them, 2026-12-10): her
# "reasonably short" bowsprit of one piece (Design-Ship-Polacre.md §1, row 2), her three head sails
# and her storm staysail cut from her file's corners, tacked at x +16.95, +18.66 and +20.37, the
# outer jib's 0.37 m inside the drawn end at +20.74 (`BOWSPRIT_DRAWN`'s stand-in)
ONE_PIECE_BOWSPRIT: set[str] = set(POLACRES)


@needs_node
@pytest.mark.parametrize("path", PROFILED)
def test_the_bowsprit_stands_from_the_stem_head_its_length_up_to_its_ends_height(tmp_path, path):
    """Indf §12.3: the heel at the stem head, or the rail there if that is lower (the razee's), or,
    a spar whose end's height gives no rise from there, at the rail at the stem (`LEVEL_ROOT_M`).
    B5.3 (the lead's ruling of 2026-10-29, Ext §6.2): the whole spar from there, as long as the
    file has it, up to its end's height above the datum, so that the yards under it hang from a
    bowsprit that stands where the file has it; the jib-boom from its end, as before.

    Old beside new: B5.1 drew the heel there and kept the end where a heel on the datum put it,
    `x_m` + sqrt(L^2 - min(H, 0.95 L)^2) forward at deck + H, so that the drawn spar fell short
    of the file's length; its end now stands at the same height the file's length farther forward
    (BOWSPRIT_END_FORWARD_OF_B5_1). Her stage B laid the file's root on the stem head (x_m 24.63
    to 25.15, length 14.1 to 13.5 m), so the drawn steeve is her 27 degrees with no viewer change
    (it was 32.8 on the 64 with the root at the knighthead's cap), the razee's 27.8, her heel
    lowered 0.12 m to her rail; and the end's move from B5.1's rule falls with it, 1.773 to 1.004
    m on the 64, 1.692 to 0.941 on the razee. The eight's, `BOWSPRIT_DRAWN`.

    Package 135 (V-g48): a spar her file takes through her stem (`THROUGH_HER_STEM`) leaves her
    stem's fore face at its `x_m`, its file's length outboard of it, its end where the file has it;
    `test_a_bowsprit_through_her_stem_carries_her_head_stays` holds the rest. And a boomkin laid on
    her beak (`LAID_ON_HER_HEAD`, the xebecs') lies from heel to end where her file has it."""
    graph = graph_of(path)
    profile = graph["hull"]["profile"]
    deck = graph["hull"]["deck_height_m"]
    got = run_js(tmp_path, {"graph": graph}, SPARS_DRAWN)
    (bowsprit,) = [s for s in graph["spars"] if s["class"] == "bowsprit"]
    heel, tip = got["bowsprit"]
    hx, hz = profile["stem_m"][-1]
    length, height = bowsprit["length_m"], bowsprit["height_m"]
    if path in THROUGH_HER_STEM:
        # her file's length is what lies outboard of her stem at its `x_m` (package 135, V-g48)
        rise = (tip[2] - heel[2]) / (tip[0] - heel[0])
        x = bowsprit["x_m"]
        leaves = [x, 0.0, heel[2] + rise * (x - heel[0])]
        assert leaves[2] == pytest.approx(THROUGH_HER_STEM[path], abs=0.001)
        assert math.dist(leaves, tip) == pytest.approx(length)
        # its end's height as filed, within the centimetre her file's tacks are given to
        assert tip[2] == pytest.approx(deck + height, abs=0.005)
    elif path in LAID_ON_HER_HEAD:
        (heel_x, heel_z), (end_x, end_z), _ = LAID_ON_HER_HEAD[path]
        assert heel == pytest.approx([heel_x, 0.0, heel_z], abs=0.001)
        assert tip == pytest.approx([end_x, 0.0, end_z], abs=0.001)
        # her file's length, within the centimetre its line is given to
        assert math.dist(heel, tip) == pytest.approx(length, abs=0.01)
    else:
        rail = interp(profile["rail_m"], hx)
        root = LEVEL_ROOT_M[path][0] if path in LEVEL_ROOT_M else min(hz, rail)
        assert heel == pytest.approx([hx, 0.0, root], abs=0.001)
        assert math.dist(heel, tip) == pytest.approx(length)
        assert tip[2] == pytest.approx(max(deck + height, heel[2]))
    assert tip[1] == 0.0
    assert tip[0] > heel[0]
    # old (B5.1) beside new
    rise = min(height, 0.95 * length)
    old_tip = [bowsprit["x_m"] + math.sqrt(length * length - rise * rise), 0.0, deck + rise]
    forward, drawn_steeve = BOWSPRIT_DRAWN[path]
    assert tip[0] - old_tip[0] == pytest.approx(forward, abs=0.001)
    steeve = math.degrees(math.atan2(tip[2] - heel[2], tip[0] - heel[0]))
    assert steeve == pytest.approx(drawn_steeve, abs=0.01)
    # the jib-boom from the bowsprit's end, its length up to its own end's height
    for jib_boom in [s for s in graph["spars"] if s["class"] == "jib_boom"]:
        jib_heel, jib_end = got[jib_boom["id"]]
        assert jib_heel == pytest.approx(tip)
        assert math.dist(jib_heel, jib_end) == pytest.approx(jib_boom["length_m"])
        assert jib_end[2] == pytest.approx(deck + jib_boom["height_m"])
    if path == RAZEE:
        assert heel[2] < hz  # her rail at the stem head stands below the stem head


BARE = " with her profile taken away"
# No file comes without a profile since the hull step: each file's graph, in the test
WITHOUT_PROFILE = [f"{p}{BARE}" for p in PROFILED]


def graph_of_case(case: str) -> dict:
    """The file's served graph, or, for a case of `WITHOUT_PROFILE`, that with no profile."""
    if case.endswith(BARE):
        return without_profile(graph_of(case.removesuffix(BARE)))
    return graph_of(case)


@needs_node
@pytest.mark.parametrize("case", WITHOUT_PROFILE)
def test_a_graph_with_no_profile_is_drawn_as_before_point_for_point(tmp_path, case):
    """A graph with no profile, on an in-test document since every file carries one
    (Build-Ships.md §2.6, the landing of SW-2 with SW-2b.2): its hull, masts' feet and bowsprit
    are drawn as they were before package 75."""
    graph = graph_of_case(case)
    got = run_js(
        tmp_path,
        {"graph": graph},
        """
        const sk = P.buildSkeleton(d.graph, null);
        const spars = {};
        Object.keys(sk.spars).forEach(id => { spars[id] = [sk.spars[id].a, sk.spars[id].b]; });
        return {hull: P.hullFigures(d.graph.hull), spars: spars,
                inSkeleton: sk.figures.filter(f => f.kind === 'hull').length};
        """,
    )
    want = todays_lens(graph["hull"])
    assert len(got["hull"]) == len(want) == got["inSkeleton"]
    for drawn, then in zip(got["hull"], want, strict=True):
        assert drawn.get("part") == then["part"] and drawn.get("side") == then.get("side")
        assert len(drawn["pts"]) == len(then["pts"])
        for p, q in zip(drawn["pts"], then["pts"], strict=True):
            assert p == pytest.approx(q, abs=1e-9)
    deck = graph["hull"]["deck_height_m"]
    for spar in graph["spars"]:
        if spar["class"] in ("mast", "bowsprit"):
            assert got["spars"][spar["id"]][0] == pytest.approx([spar["x_m"], 0.0, deck])


NO_HOLLOW = (
    STATIONS
    + """
    const figs = P.hullFigures(d.hull).filter(f => f.part !== 'outline');
    function winding(pt, poly) {
      let w = 0;
      for (let i = 0; i < poly.length; i++) {
        const a = poly[i], b = poly[(i + 1) % poly.length];
        const cross = (b.x - a.x) * (pt.y - a.y) - (pt.x - a.x) * (b.y - a.y);
        if (a.y <= pt.y) { if (b.y > pt.y && cross > 0) w++; }
        else if (b.y <= pt.y && cross < 0) w--;
      }
      return w;
    }
    function nearEdge(pt, poly, tol) {
      for (let i = 0; i < poly.length; i++) {
        const a = poly[i], b = poly[(i + 1) % poly.length];
        const dx = b.x - a.x, dy = b.y - a.y, l2 = dx * dx + dy * dy;
        const t = l2 ? Math.max(0, Math.min(1, ((pt.x - a.x) * dx + (pt.y - a.y) * dy) / l2)) : 0;
        if (Math.hypot(pt.x - a.x - t * dx, pt.y - a.y - t * dy) <= tol) return true;
      }
      return false;
    }
    // a station's half-breadth and x at height z (a closure's x moves up its line)
    function atZ(s, z) {
      const pts = s.pts;
      let hb = pts[0][1], x = pts[0].length > 2 ? pts[0][2] : s.x;
      for (let i = 1; i < pts.length; i++) {
        const p = pts[i - 1], q = pts[i];
        if (z >= p[0] && z <= q[0]) {
          const t = q[0] > p[0] ? (z - p[0]) / (q[0] - p[0]) : 1;
          hb = p[1] + (q[1] - p[1]) * t;
          if (p.length > 2) x = p[2] + (q[2] - p[2]) * t;
        }
      }
      return [hb, x];
    }
    // the ends, closed: seen ahead, a station forward of the rail's end is hidden by figures
    // at or forward of it (the stem, the head rule's face); seen astern, a station abaft the
    // post at the water by figures at or abaft it (the counter, the transom)
    const prof = d.hull.profile;
    const railEnd = prof.rail_m[prof.rail_m.length - 1][0];
    let post = -Infinity;
    for (let i = 1; i < prof.stern_m.length; i++) {
      const p = prof.stern_m[i - 1], q = prof.stern_m[i];
      if (p[1] <= 0 && q[1] >= 0) post = p[0] + (q[0] - p[0]) * (0 - p[1]) / (q[1] - p[1]);
    }
    const out = {};
    [0, Math.PI].forEach(facing => {
      const proj = P.makeProjector(facing, 0);
      const polys = figs.map(f => f.pts.map(proj));
      const along = figs.map(f => {
        const fx = f.pts.map(p => p[0]);
        return [Math.min(...fx), Math.max(...fx)];
      });
      const boxes = polys.map(pl => {
        const xs = pl.map(p => p.x), ys = pl.map(p => p.y);
        return [Math.min(...xs) - 0.01, Math.max(...xs) + 0.01,
                Math.min(...ys) - 0.01, Math.max(...ys) + 0.01];
      });
      let samples = 0, ends = 0;
      const hollow = [], open = [];
      stationsOf(d.hull).forEach(s => {
        const z0 = s.pts[0][0], z1 = s.pts[s.pts.length - 1][0];
        if (z1 - z0 < 1e-6) return;
        for (let i = 1; i < 10; i++) {
          const z = z0 + (z1 - z0) * i / 10;
          const [hb, x] = atZ(s, z);
          const end = facing === 0 ? x >= railEnd - 1e-6 : x <= post + 1e-6;
          const before = k => (facing === 0 ? along[k][1] >= x - 1e-6 : along[k][0] <= x + 1e-6);
          for (let j = -9; j <= 9; j++) {
            const pt = proj([x, hb * j / 10, z]);
            const hit = k => {
              const b = boxes[k];
              if (pt.x < b[0] || pt.x > b[1] || pt.y < b[2] || pt.y > b[3]) return false;
              return winding(pt, polys[k]) !== 0 || nearEdge(pt, polys[k], 0.005);
            };
            samples++;
            if (!polys.some((pl, k) => hit(k))) hollow.push([x, hb * j / 10, z]);
            if (!end) continue;
            ends++;
            if (!polys.some((pl, k) => before(k) && hit(k))) open.push([x, hb * j / 10, z]);
          }
        }
      });
      let widest = 0;
      polys.forEach(pl => pl.forEach(p => { widest = Math.max(widest, Math.abs(p.x)); }));
      out[facing === 0 ? 'ahead' : 'astern'] = {
        samples: samples, hollow: hollow.slice(0, 5), n: hollow.length, widest: widest,
        ends: ends, open: open.slice(0, 5), nOpen: open.length};
    });
    return out;
"""
)


@needs_node
@pytest.mark.parametrize(("path", "builder"), DRAWN_BY)
def test_ahead_and_astern_no_station_is_hollow_and_the_widest_is_her_greatest_half_breadth(
    tmp_path, path, builder
):
    """Seen dead ahead and dead astern, every station's section lies inside the hull's figures
    (one polygon a side left the hull hollow there: Build-Ships.md §6), and the drawn hull is
    as wide as her greatest half-breadth within a centimetre: `breadth_m`'s on B5.1's stations,
    the served stations' on B5.6's. At the ends the hull is closed by what stands before the
    station: seen ahead, the stem and the head rule's face across the bow; seen astern, the
    counter closing in to the post under the transom."""
    hull = hull_of(path, builder)
    if builder == "profile":
        greatest = max(max(p[1], p[2]) for p in hull["profile"]["breadth_m"])
    else:
        greatest = max(p[2] for station in hull["stations"] for p in station)
    got = run_js(tmp_path, {"hull": hull}, NO_HOLLOW)
    # the schooners' rail runs to the stem head: seen ahead, no station stands forward of its end
    no_bow_to_close = hull["profile"]["rail_m"][-1][0] >= hull["profile"]["stem_m"][-1][0] - 1e-6
    for view, seen in got.items():
        assert seen["samples"] > 1000, view
        assert seen["ends"] > 100 or (view == "ahead" and no_bow_to_close), view
        assert seen["n"] == 0, (view, seen["hollow"])
        assert seen["nOpen"] == 0, (view, seen["open"])
        assert seen["widest"] == pytest.approx(greatest, abs=0.01), view


@needs_node
@pytest.mark.parametrize(("path", "builder"), DRAWN_BY)
def test_no_side_figure_stands_forward_of_the_head_rule_above_the_water(tmp_path, path, builder):
    """Above the water every point of the side lies within her profile: the rail, the head rule
    to the stem head, the stem down to the water, and the stern's line up to the taffrail; so
    the bow never rakes aft of the stem, nor runs forward of the head rule. A stem head standing
    over the rail's end at its x, a post (the xebec's), is the head rule upright: the region runs
    up it to the stem head and down the stem."""
    hull = hull_of(path, builder)
    profile = hull["profile"]
    rail, stem, stern = profile["rail_m"], profile["stem_m"], profile["stern_m"]

    def x_at_water(line):
        for (x0, z0), (x1, z1) in zip(line, line[1:], strict=False):
            if z0 <= 0.0 <= z1:
                return x0 + (x1 - x0) * (0.0 - z0) / (z1 - z0)
        raise AssertionError("the line does not cross the water")

    region = [tuple(p) for p in rail]
    post = abs(stem[-1][0] - rail[-1][0]) < 1e-6 and stem[-1][1] > rail[-1][1] + 0.001
    if stem[-1][0] > rail[-1][0] or post:
        region.append(tuple(stem[-1]))
    region += [tuple(p) for p in reversed(stem[:-1]) if p[1] > 0.0]
    region += [(x_at_water(stem), 0.0), (x_at_water(stern), 0.0)]
    region += [tuple(p) for p in stern if p[1] > 0.0]
    got = run_js(
        tmp_path,
        {"hull": hull},
        "return P.hullFigures(d.hull).filter(f => f.part === 'side').map(f => f.pts);",
    )
    above = [(p[0], p[2]) for pts in got for p in pts if p[2] > 1e-6]
    assert above
    assert [p for p in above if not inside_or_on(p, region)] == []
    # the stem head, or the stem's fore edge where it stands forward of its head (the lugger's):
    # its foremost point at the water or above it, as the side's (the xebec's is her cutwater at
    # her load line, x +16.62, where a side point above the water stands at most at her stem's
    # face, +16.27; package 90, the lead's nudge 178, item 3)
    water_up = [p[0] for pts in got for p in pts if p[2] >= -1e-9]
    assert max(water_up) == pytest.approx(max(q[0] for q in stem if q[1] >= 0.0), abs=1e-6)


CLOSED = """
    const figs = P.hullFigures(d.hull);
    let finite = true;
    figs.forEach(f => f.pts.forEach(p => p.forEach(c => {
      if (!Number.isFinite(c)) finite = false;
    })));
    const fewest = Math.min(...figs.filter(f => f.part !== 'outline').map(f => f.pts.length));
    const loops = {};
    ['starboard', 'larboard'].forEach(side => {
      const key = p => p.map(c => c.toFixed(6)).join(',');
      const near = {};
      figs.filter(f => f.part === 'outline' && f.side === side).forEach(f => {
        for (let i = 1; i < f.pts.length; i++) {
          const a = key(f.pts[i - 1]), b = key(f.pts[i]);
          if (a === b) continue;
          (near[a] = near[a] || []).push(b);
          (near[b] = near[b] || []).push(a);
        }
      });
      const keys = Object.keys(near);
      const seen = new Set(keys.slice(0, 1));
      const todo = keys.slice(0, 1);
      while (todo.length) {
        near[todo.pop()].forEach(n => { if (!seen.has(n)) { seen.add(n); todo.push(n); } });
      }
      const odd = keys.filter(k => near[k].length !== 2);
      loops[side] = {vertices: keys.length, reached: seen.size, odd: odd.length,
                     oddAt: odd.map(k => [k, near[k].length])};
    });
    return {n: figs.length, finite: finite, fewest: fewest, loops: loops,
            parts: Array.from(new Set(figs.map(f => f.part))).sort()};
"""


# The exact files that rightly have none of a part, each read (the lead's point 10, 2026-10-31, the
# guard turned and not loosened: Build-Ships.md §5.7, and each file's `hull.profile`). Every other
# file must draw the part, a ship landing among them: she joins a set here only by her own lines.
# Galleries and lights: eight have none (§5.7's brig "no galleries or lights"; the cutter's and the
# smack's counters, the lugger's round stern and the schooners' plain transoms as their sheets draw
# them). The head: the cutter, the smack and the lugger (§5.7's "no head"; the note's "the cutter,
# the smack" with the lugger read beside them). No transom on the lugger's round stern; no wale on
# the schooners' plate; no ports cut in the side, so no band, on the lugger and the smack. The
# *Neufchatel* (package 75, B2), a privateer of her build, has neither gallery nor light: her lines
# draw a raked transom with no counter and no quarter gallery, and the two squares at its top on
# both her body plans are read as stern ports with no gun in them, not lights (Neuf-D §3.3, §3.5:
# "no galleries, no lights"). The corvette *Diana* (package 90), flush-decked, files neither: her
# plan draws no quarter gallery and no stern lights (Dia-D §3.1), and a band of lights over her
# knuckle would stand partly above her bulwark rail with no cabin under a quarterdeck behind it,
# the flush-decked brig's case (the lead's ruling of nudge 32: none filed, JUDGEMENT, until the
# owner's sheets show them). Old beside new: her first five commits filed a judged band of four,
# no gallery, and she was in no set, so this case raised on her gallery.
NO_GALLERY_OR_LIGHT = {
    BRIG,
    MERCHANT_BRIG,
    CUTTER,
    LUGGER,
    SMACK,
    SCHOONER,
    PRIVATEER,
    NEUFCHATEL,
    DIANA,
}
# A recorded departure, not a reading: her main wale is not yet read on her lines (Neuf-D §3.2,
# `wales_m` "not written until read"; §3.7 task 6, not taken at B2), so her file files none and
# none is drawn. She leaves the set when the wale is read, or the lead rules her plate without one.
# The polacre (package 90) left the set on the owner's P-8 (2026-12-12, "Yes, all three": the wale
# as pictured in package 135's pictures, a judgement by the tartane's rule). Old: no wale filed, as
# no depth of hers is read (Steel's rule gives its lower edge with her lower height of breadth,
# pages-polacre.md §2.2), so she stood here by the lead's nudge 184. New: her files file it, the
# tartane's band at its middle carried by her breadth, 0.30 m deep on her breadth line, its lower
# edge 0.04 m under the line, its top 0.02 m under her stern chase ports' sill on both files
# (measured, 2026-12-12); no port moved for it.
WALE_UNREAD = {NEUFCHATEL}
# The bilander (package 75, B4) has her lights and no gallery: Gwyn's stern view draws her stern
# round with three oval lights in one band, and the oval badge on each quarter is carving in
# scrollwork, not a gallery (Bil-D §3.2, "Carving and paint in words"), so that she files
# `lights_m` and no `galleries_m`. Her round stern, as the lugger's, has no transom.
LIT_WITH_NO_GALLERY = {BILANDER}
# A recorded departure, not a reading (package 90, for the lead): the *Diana*'s eleven ports a side
# are cut in her side, each one's middle 0.56 to 0.68 m under her rail, but her one tier, `upper`,
# also holds the 1817 fit's place over the rail by the mizen (x -12.09, its triple 5 cm under the
# rail, the 64's convention), whose middle stands 0.28 m over it. The viewer reads a tier's ports
# as cut in the side only when every one of them is (`portsInSide`, PORT_BANDS), so no band is
# drawn for her (measured at her landing: no band face). The 64's and the 74's places over the
# rail stand in tiers of their own (forecastle, roundhouse); a flush-decked ship has no other deck
# word for hers. She leaves the set when the viewer reads a tier's band by its ports alone (the
# gun placer's own test, `viewer_guns.is_port`), or the lead rules her place over the rail filed
# otherwise.
BAND_UNDRAWN = {DIANA}
# The tartane (package 90): Chapman's Pl. LVII No. 16, her lines, draws a sharp stern, the planking
# closing on a raked post with no transom, no counter, no gallery and no light (pages-tartane.md
# §5.5, read), so that her files file a round stern with no `lights_m` and no `galleries_m`, as the
# lugger's; the trader, no war tartane, files no ports, so no band (the guarda-costa's four a side
# make hers)
SHARP_STERNED = set(TARTANES)
# The xebec (package 90): *Liebre*'s profile draws her stern raked about 29 degrees with no gallery,
# her railed platform over it (pages-liebre.md §5, the stern's row, measured); a profile shows no
# transom's face, so no stern light is read and none is filed (JUDGEMENT, Xeb-D §3.2). Her files
# file a raked square stern with no `galleries_m` and no `lights_m`, as the brig's has none
UNGALLERIED_XEBECS = set(XEBECS)
# The polacre (package 90): the owner's reading of Monleón's print gives her a stepped sheer at a
# raised quarterdeck and leaves her stern undescribed (Design-Ship-Polacre.md §17.1), and no source
# reads a quarter gallery or a stern light on her; her files file a square stern (JUDGEMENT, its
# §3.1) with no `galleries_m` and no `lights_m` (measured on her files, 2026-12-10)
UNGALLERIED_POLACRES = set(POLACRES)
# a ship's boat (package 82: her drawing by rule) has no gallery, no stern light, no head
# and no ports, a square transom and a rubbing strake for her wale
RIGHTLY_WITHOUT = {
    "gallery": NO_GALLERY_OR_LIGHT
    | LIT_WITH_NO_GALLERY
    | SHARP_STERNED
    | UNGALLERIED_POLACRES
    | UNGALLERIED_XEBECS
    | set(BOATS),
    "light": NO_GALLERY_OR_LIGHT
    | SHARP_STERNED
    | UNGALLERIED_POLACRES
    | UNGALLERIED_XEBECS
    | set(BOATS),
    "head": {CUTTER, LUGGER, SMACK} | set(BOATS),
    "transom": {LUGGER, BILANDER} | SHARP_STERNED,
    "wale": {SCHOONER, PRIVATEER} | WALE_UNREAD,
    "band": {LUGGER, SMACK, TARTANE} | set(BOATS) | BAND_UNDRAWN,
}
# The *Neufchatel*'s stem meets her water at her rabbet's x, 16.35 m, where her `breadth_m` gives
# the stem's siding at the water, 0.14 m (Neuf-D §3.2), so that her last station stands on her
# stem's foot, its lowest point out of the form at z -8.0e-10, a float's residue for nil. Until
# package 75's B2b `form._closure` kept it and her `stem_m`'s (16.35, 0.0) as two levels, served
# to the millimetre as one point twice, and her low line ran out to the station's foot and back,
# the vertex met four times a side (the departure `OUTLINE_MET_TWICE_AT`, B2). The closure now
# takes levels within a millimetre as one (`form.CLOSURE_LEVEL_M`, the lead's ruling of
# 2026-11-07), and her outline closes on the served stations as on B5.1's, every vertex met twice.
GALLERIED = [p for p in PROFILED if p not in RIGHTLY_WITHOUT["gallery"]]
LIT = [p for p in PROFILED if p not in RIGHTLY_WITHOUT["light"]]
HEADED = [p for p in PROFILED if p not in RIGHTLY_WITHOUT["head"]]
TRANSOMED = [p for p in PROFILED if p not in RIGHTLY_WITHOUT["transom"]]
# the files whose stern, seen from abaft, takes the stern's layer: a transom, or a round stern's
# lights (the bilander's, package 75, B4: her three from 135 to 225 degrees, after the rest of
# her hull, measured at her landing); the lugger's round stern has neither
STERN_LAYERED = [p for p in PROFILED if p in TRANSOMED or p in LIT]


def parts_filed(profile: dict) -> set[str]:
    """Which of `RIGHTLY_WITHOUT`'s parts a profile files the keys for."""
    stern = profile["form"]["stern"]
    filed = set()
    if stern.get("galleries_m"):
        filed.add("gallery")
    if stern.get("lights_m"):
        filed.add("light")
    if profile.get("head_m"):
        filed.add("head")
    if stern["type"] != "round":
        filed.add("transom")
    if profile.get("wales_m") or profile.get("channel_wales_m"):
        filed.add("wale")
    return filed


@needs_node
@pytest.mark.parametrize(
    ("path", "builder"),
    [(p, "served") for p in EVERY_SHIP] + [(p, "profile") for p in PROFILED],
)
def test_every_file_draws_a_closed_hull_with_no_nan(tmp_path, path, builder):
    """Every file's hull: no coordinate that is not a number, every filled figure a polygon, each
    side's outline one closed line, the rail along the top, the stem, the low edge and the stern;
    and on the served stations (B5.6) exactly the parts it should draw. The case that demanded
    gallery, light and head parts of every profiled file is turned, not loosened: `RIGHTLY_WITHOUT`
    names the exact files that have none of each, and every other file must draw it, both ways
    round, and the file's own keys must say the same. Every vertex of each outline is met twice,
    the *Neufchatel*'s at her stem's foot among them since her closure's levels within a
    millimetre are one (package 75, B2b: four times there, `OUTLINE_MET_TWICE_AT`, before)."""
    hull = graph_of(path)["hull"]
    if builder == "profile":
        del hull["stations"]
    got = run_js(tmp_path, {"hull": hull}, CLOSED)
    assert got["finite"] and got["fewest"] >= 3
    if "profile" not in hull:  # a ship's boat, her drawing being package 82's last step
        assert path in BOATS and got["n"] == 4 and got["parts"] == ["deck", "side", "transom"]
        return
    drawn = set(got["parts"])
    assert drawn >= {"side", "outline", "deck", "bottom"}
    if builder == "served":
        filed = parts_filed(hull["profile"])
        for part, files in RIGHTLY_WITHOUT.items():
            assert (part in drawn) == (path not in files), part
            if part != "band":  # a band is the viewer's reading of the ports, not a key of its own
                assert (part in filed) == (path not in files), part
    for side, loop in got["loops"].items():
        assert loop["vertices"] > 20, side
        assert loop["oddAt"] == [] and loop["reached"] == loop["vertices"], (side, loop)


def test_the_sets_of_files_with_no_part_name_files_that_exist():
    """A set of `RIGHTLY_WITHOUT` stays exact: no stale name in it, and a ship landing is demanded
    every part until her own lines put her in a set."""
    for part, files in RIGHTLY_WITHOUT.items():
        assert files <= set(EVERY_SHIP), part
        assert files, part
    assert set(PILOT) <= set(EVERY_SHIP) - set().union(*RIGHTLY_WITHOUT.values())


@needs_node
@pytest.mark.parametrize("case", WITHOUT_PROFILE)
def test_a_graph_with_no_profile_draws_its_lens_with_no_nan(tmp_path, case):
    """With no profile (`WITHOUT_PROFILE`, in the test) the hull is the four faces of the lens."""
    got = run_js(tmp_path, {"hull": graph_of_case(case)["hull"]}, CLOSED)
    assert got["finite"] and got["fewest"] >= 3
    assert got["n"] == 4 and got["parts"] == ["deck", "side", "transom"]


@needs_node
def test_a_hand_written_profile_of_rail_and_breadth_alone_is_drawn_closed(tmp_path):
    """A profile need give only `rail_m` and `breadth_m` (Build-Ships.md §5.2): with no stem, no
    stern and no section, the side is today's three points a station, closed aft by a transom
    and forward by the bow's face, its outline one closed line each side."""
    hull = {
        "length_waterline_m": 20.0,
        "beam_m": 6.0,
        "deck_height_m": 1.2,
        "profile": {
            "rail_m": [[-10.0, 2.0], [10.0, 2.5]],
            "breadth_m": [[-8.0, 2.0, 2.0], [0.0, 3.0, 2.8], [8.0, 2.0, 2.2]],
        },
    }
    got = run_js(tmp_path, {"hull": hull}, CLOSED)
    assert got["finite"] and got["fewest"] >= 3
    assert got["parts"] == ["bottom", "bulkhead", "outline", "side", "transom"]
    for side, loop in got["loops"].items():
        assert loop["odd"] == 0 and loop["reached"] == loop["vertices"] > 20, (side, loop)
    cut = run_js(
        tmp_path,
        {"hull": hull},
        """
        const s = P.profileHull(d.hull.profile).stations.find(st => st.x === 0);
        return s.pts;
        """,
    )
    # today's cut at 0.92 of the water's half-breadth, the water, and the rail
    assert cut == [pytest.approx(p) for p in ([-0.8, 0.92 * 3.0], [0.0, 3.0], [2.25, 2.8])]


@needs_node
def test_the_lifts_of_every_yard_run_from_its_arms_to_the_masthead_above(tmp_path):
    """The owner's answer (Build-Ships.md §19.1 item 7; §6): each lift the file carries drawn
    faint, a line as the braces are, from its yard's arm on its side up to the head of the mast
    the yard hangs on; a yard sent down on deck has none drawn."""
    ship = make_ship(FRIGATE)
    for sid in ship.groups["plain sail"]:
        ship.sails[sid].state = SailState.SET
    data = ship_state(ship)
    got = run_js(
        tmp_path,
        data,
        """
        const sk = P.buildSkeleton(d.graph, d.snap);
        const drawn = sk.figures.filter(f => f.kind === 'spar' && !(sk.spars[f.id] || {}).onDeck)
            .map(f => f.id);
        const lifts = sk.figures.filter(f => f.kind === 'line' && f.cls === 'lift').map(f => {
          const y = sk.spars[f.of];
          return {id: f.id, pts: f.pts, a: y.a, b: y.b, head: y.parent.head};
        });
        return {drawn: drawn, lifts: lifts};
        """,
    )
    lines = {ln["id"]: ln for ln in data["graph"]["lines"] if ln["class"] == "lift"}
    yards = {s["id"] for s in data["graph"]["spars"] if s["class"] == "yard"}
    drawn = set(got["drawn"])
    should = {lid for lid, ln in lines.items() if ln["of"] in yards and ln["of"] in drawn}
    assert {lift["id"] for lift in got["lifts"]} == should
    assert len(should) >= 16  # the courses', the topsails' and the topgallants'
    for lift in got["lifts"]:
        arm = lift["b"] if lines[lift["id"]]["side"] == "starboard" else lift["a"]
        assert lift["pts"] == [pytest.approx(arm), pytest.approx(lift["head"])], lift["id"]


# ---------------------------------------------------------------------------
# Package 75 (B5.6, docs/design/Build-Ships.md §6 "The form's drawing"): the served stations
# ---------------------------------------------------------------------------

UNDERWATER_HEEL = math.radians(20.0)  # projection.js's UNDERWATER_HEEL_DEG


def drawn_floor(station: list) -> float:
    """§6: how deep a served station is drawn, D = max(0.8 m, its half-breadth at the water x
    tan 20 deg), no deeper than the hull (its own lowest point), as a height."""
    zs = [p[1] for p in station]
    water = interp([(p[1], p[2]) for p in station], 0.0) if zs[0] < 0.0 < zs[-1] else 0.0
    return max(-max(0.8, water * math.tan(UNDERWATER_HEEL)), zs[0])


def x_at_height(line: list, z: float) -> float:
    """Where a line of [x, z, ...] points, z rising (the stem's, the stern's, the knee's), stands
    at height z: its x, held beyond its ends."""
    return interp([(p[1], p[0]) for p in line], z)


def flat_pts(points: list) -> list[float]:
    """A figure's points as one list of numbers, for `pytest.approx`."""
    return [c for p in points for c in p]


@needs_node
@pytest.mark.parametrize("path", PROFILED)
def test_the_strips_lie_on_the_served_stations_within_a_millimetre(tmp_path, path):
    """Every corner of the side's strips is a point of a served station, or on one between two
    of its points where the drawn depth cuts it, within a millimetre; and every served point
    above the drawn depth is a corner of the strips on both sides."""
    hull = graph_of(path)["hull"]
    stations = hull["stations"]
    got = run_js(
        tmp_path,
        {"hull": hull},
        "return P.hullFigures(d.hull).filter(f => f.part === 'side').map(f => [f.side, f.pts]);",
    )
    corners = {"starboard": set(), "larboard": set()}
    raw = {"starboard": [], "larboard": []}
    for side, pts in got:
        corners[side] |= {(round(x, 3), round(y, 3) + 0.0, round(z, 3)) for x, y, z in pts}
        raw[side] += pts
    reach = [(min(p[0] for p in s) - 0.001, max(p[0] for p in s) + 0.001) for s in stations]

    def on_a_station(x, hb, z):
        for (lo, hi), s in zip(reach, stations, strict=True):
            if not lo <= x <= hi:
                continue
            for a, b in zip(s, s[1:], strict=False):
                if not min(a[1], b[1]) - 1e-6 <= z <= max(a[1], b[1]) + 1e-6:
                    continue
                if b[1] == a[1]:  # two points at one height (a transom's foot): either
                    near = [a, b]
                else:
                    t = (z - a[1]) / (b[1] - a[1])
                    near = [(a[0] + (b[0] - a[0]) * t, z, a[2] + (b[2] - a[2]) * t)]
                if any(abs(q[0] - x) <= 0.001 and abs(q[2] - hb) <= 0.001 for q in near):
                    return True
        return False

    for side, sign in (("starboard", 1), ("larboard", -1)):
        assert all(sign * c[1] >= 0.0 for c in raw[side]), side
        off = [c for c in raw[side] if not on_a_station(c[0], sign * c[1], c[2])]
        assert off == [], (side, off[:5])
        for s in stations:
            floor = drawn_floor(s)
            for x, z, hb in s:
                if z >= floor - 1e-9:
                    key = (round(x, 3), round(sign * hb, 3) + 0.0, round(z, 3))
                    assert key in corners[side], (side, [x, z, hb])


# The files whose transom is wider across its top than at its knuckle, the face flaring as it
# rises: none. Every transom is widest at its knuckle, the stern tumbling home above it. The set
# stays as the mechanism (the lead's ruling of 2026-11-07, package 75's B2b): the *Neufchatel* was
# in it at B2, her body plan's 15.8 ft at the foot read at 3.2-3.9 ft above her water, below her
# knuckle at 4.65 ft (`transom_hb_m` [2.46, 2.41]); re-read at the knuckle's height, 16.6 ft
# across, her transom tumbles home above it as every other does ([2.46, 2.53]; Neuf-D §3.5).
FLARED_TRANSOM: set[str] = set()
# The square sterns that file no round-up, each named with its reason (the lead's ruling of nudge
# 32: a stern that merely forgets the key still raises here). The corvette *Diana* (package 90):
# her stern is read on her body plan's aftermost upright line, its knuckle the sheer's (Pages §5.5,
# JUDGEMENT, the stern's reading not closing), and no round-up of the wing transom is read on it,
# so her file files none and the viewer draws her transom's foot straight across at the knuckle,
# with no arch and no tuck under it (`round_up_m` absent is the viewer's 0). She leaves the set
# when a round-up is read on her plan or on the owner's sheets.
ROUND_UP_UNREAD = {DIANA}


@needs_node
@pytest.mark.parametrize("path", TRANSOMED)
def test_the_transom_stands_at_the_taffrail_and_transom_hb_m_its_foot_rounded_up(tmp_path, path):
    """A square or raked stern's transom (§6): its top across the taffrail (`stern_m`'s top) at
    `transom_hb_m`'s first, within a centimetre; its foot at its edges the knuckle
    (`knuckle_z_m`), where it stands at the stern's line's half-breadth (`transom_hb_m`'s
    second, straight to the first at the taffrail: form.py's closure), and from there rounded up
    `round_up_m` to the middle line, the middle the higher as a beam rounds up (the 64's wing
    transom on her body plan: 6 ft 9 in above WL1 at the middle line, 6 ft 4 1/2 in at its
    ends); the tuck under the arch closes the stern down to the knuckle; every point of it on the
    stern's line at its height. The face is widest at its knuckle, or at its top on a transom that
    flares above the knuckle (`FLARED_TRANSOM`, empty since package 75's B2b: the *Neufchatel*'s
    alone at B2, before her knuckle's breadth was read at its height). A stern that files no
    round-up is named with its reason (`ROUND_UP_UNREAD`, the *Diana*'s since package 90): its
    foot straight across at the knuckle, no tuck; every other must file one."""
    hull = graph_of(path)["hull"]
    profile = hull["profile"]
    stern = profile["form"]["stern"]
    assert stern["type"] in ("square", "raked")
    zk, (hb_top, hb_knuckle) = stern["knuckle_z_m"], stern["transom_hb_m"]
    unread = path in ROUND_UP_UNREAD
    assert (stern.get("round_up_m") is None) == unread, (
        f"{path}: a square stern files its round-up, or is named with its reason in ROUND_UP_UNREAD"
    )
    rise = 0.0 if unread else stern["round_up_m"]
    assert unread or rise > 0.05  # the 64's 4 in, the cutter's 0.07 m
    xt, zt = profile["stern_m"][-1]
    got = run_js(
        tmp_path,
        {"hull": hull},
        """
        return P.hullFigures(d.hull).filter(f => f.part === 'transom')
          .map(f => [f.cls || '', f.pts]);
        """,
    )
    pts = [p for _cls, face in got for p in face]
    top = [p for p in pts if abs(p[2] - zt) < 1e-6]
    assert top and all(p[0] == pytest.approx(xt, abs=0.001) for p in top)
    assert min(p[1] for p in top) == pytest.approx(-hb_top, abs=0.01)
    assert max(p[1] for p in top) == pytest.approx(hb_top, abs=0.01)
    assert max(p[2] for p in pts) == pytest.approx(zt, abs=1e-6)
    # the knuckle at the edges, the widest of the face (but where the transom flares above it,
    # `FLARED_TRANSOM`, whose top is), on the stern's line's half-breadth there
    low = [p for p in pts if abs(p[2] - zk) < 1e-6]
    assert {p[1] > 0 for p in low} == {True, False}
    assert all(abs(p[1]) == pytest.approx(hb_knuckle, abs=0.001) for p in low)
    assert min(p[2] for p in pts) == pytest.approx(zk, abs=1e-6)
    assert (hb_top > hb_knuckle) == (path in FLARED_TRANSOM)
    widest = hb_top if path in FLARED_TRANSOM else hb_knuckle
    assert max(abs(p[1]) for p in pts) == pytest.approx(widest, abs=0.001)
    # the foot an arch, its crown the knuckle and the round-up at the middle line; or, with no
    # round-up read, straight across at the knuckle with no tuck under it
    tucks = [face for cls, face in got if "tuck" in cls.split()]
    if unread:
        assert tucks == []
        lowest = [face for _cls, face in got if min(q[2] for q in face) < zk + 1e-6]
        assert len(lowest) == 1
        foot = [q for q in lowest[0] if abs(q[2] - zk) < 1e-6]
        assert sorted(round(q[1], 3) for q in foot) == [-round(hb_knuckle, 3), round(hb_knuckle, 3)]
        for x, _y, z in pts:
            assert x == pytest.approx(x_at_height(profile["stern_m"], z), abs=0.01), (x, z)
        return
    assert len(tucks) == 1
    (tuck,) = tucks
    crown = max(tuck, key=lambda p: p[2])
    assert crown[1] == pytest.approx(0.0, abs=1e-9) and crown[2] == pytest.approx(zk + rise)
    for _x, y, z in tuck:
        assert z == pytest.approx(zk + rise * (1.0 - (y / hb_knuckle) ** 2), abs=0.002), (y, z)
    lowest = [
        face
        for cls, face in got
        if "tuck" not in cls.split() and min(q[2] for q in face) < zk + 1e-6
    ]
    assert len(lowest) == 1  # the face's lowest strip stands on the arch
    assert [q for q in lowest[0] if q[2] < zk + rise - 1e-9] == [
        q for q in tuck if q[2] < zk + rise - 1e-9
    ]
    for x, _y, z in pts:
        assert x == pytest.approx(x_at_height(profile["stern_m"], z), abs=0.01), (x, z)


@needs_node
@pytest.mark.parametrize("path", [SIXTY_FOUR, BILANDER])
def test_a_round_stern_has_no_transom_and_its_lights_lie_on_its_drawn_face(tmp_path, path):
    """§6: a round stern has no transom; the strips close to the middle line (form.py's closure
    there), and each band of lights is spread within its half-breadth across the drawn face, each
    mark's corners on the drawn side within a centimetre; its galleries drawn where it files them.
    The 64's stern made round here; the bilander's, the first committed round stern with lights,
    as her file has it (package 75, B4: her three in one band, 1.75 to 2.75 m, within 0.95 m of
    her middle line; since her counter is drawn to its half-breadths, the lead's ruling (11) of
    2026-11-09, on her counter from x -11.23 to -11.65, where they stood from -10.87 to -11.53,
    on her drawn face to 1.5 mm, her served stations' millimetres, where it was 0.02 mm)."""
    ship = make_ship(path)
    spec = ship.hull.spec
    p = spec.profile
    was = p.form.stern
    if was.type != "round":
        stern = HullStern(type="round", galleries_m=was.galleries_m, lights_m=was.lights_m)
        spec = replace(spec, profile=replace(p, form=replace(p.form, stern=stern)))
        ship.hull.spec = spec
    hull = queries.ship_graph(ship)["hull"]
    assert hull["profile"]["form"]["stern"]["type"] == "round"
    assert all(hb == 0.0 for _x, _z, hb in hull["stations"][0])
    got = run_js(
        tmp_path,
        {"hull": hull},
        """
        const figs = P.hullFigures(d.hull);
        return {parts: Array.from(new Set(figs.map(f => f.part))).sort(),
                lights: figs.filter(f => f.part === 'light').map(f => [f.band, f.pts])};
        """,
    )
    assert "transom" not in got["parts"]
    assert {"light", "side"} <= set(got["parts"])
    assert ("gallery" in got["parts"]) == bool(was.galleries_m) == (path == SIXTY_FOUR)
    for b, (zl, zh, n, hb) in enumerate(was.lights_m):
        marks = [pts for band, pts in got["lights"] if band == b]
        assert len(marks) == n, b
        for pts in marks:
            assert min(q[2] for q in pts) == pytest.approx(zl, abs=0.01)
            assert max(q[2] for q in pts) == pytest.approx(zh, abs=0.01)
            for x, y, z in pts:
                assert abs(y) <= hb + 1e-9
                side = form.half_breadth_at(spec, x, z)
                assert side == pytest.approx(abs(y), abs=0.01), (x, y, z)


@needs_node
@pytest.mark.parametrize("path", GALLERIED)
def test_each_gallery_and_band_of_lights_lies_at_its_place(tmp_path, path):
    """§6, §5.0 principle 9: each tier of `galleries_m` a plain box on each quarter at its extent
    and heights within a centimetre, its inner edges on the drawn side where the side stands
    there and its outer face GALLERY_OUT_M beyond it; each band of `lights_m` n plain marks at its
    heights within a centimetre, in n even bays within its half-breadth, each the light's share
    of its bay, on the transom (the stern's line at its height). Nothing stands off the hull: a
    tier is cut to the top of the side over its extent and to the stern's line at its heights, a
    band to the transom's knuckle and taffrail. The 64's and the razee's are drawn as filed: the
    razee's stand under her taffrail since her short roundhouse is in her profile (Build-Ships.md
    §19.1 item 18), where before it they were cut to her side and her transom. The frigate's tier,
    filed from x -23.99, is cut at its foot to her stern's line there; and the 74's lower tier,
    filed from x -28.19, at its foot, 4.34 m above her water, to her stern's line at x -27.92
    (package 75, B7, measured at her step 4), her upper tier and her two bands of lights as
    filed."""
    hull = graph_of(path)["hull"]
    profile = hull["profile"]
    stern = profile["form"]["stern"]
    spec = make_ship(path).hull.spec
    rail, stern_line = profile["rail_m"], profile["stern_m"]
    taffrail = stern_line[-1][1]

    def top_over(x0, x1):
        """The top of the drawn side over [x0, x1]: through the rail's points, held abaft the
        taffrail (form.py's)."""
        xs = [x0, x1] + [x for x, _z in rail if x0 < x < x1]
        return min(interp(rail, x) for x in xs)

    tiers, cut = [], False
    for x0, x1, zl, zh in stern["galleries_m"]:
        z_top = min(zh, top_over(x0, x1))
        x_aft = max(x0, x_at_height(stern_line, zl), x_at_height(stern_line, z_top))
        cut = cut or (z_top, x_aft) != (zh, x0)
        tiers.append((x_aft, x1, zl, z_top))
    bands = []
    for zl, zh, n, hb in stern["lights_m"]:
        z_top = min(zh, taffrail)
        cut = cut or z_top != zh
        bands.append((max(zl, stern["knuckle_z_m"]), z_top, n, hb))
    # the razee's roundhouse in (B1, 2026-10-29): nothing cut on her two; the frigate's foot is,
    # and the 74's lower tier's (B7); and the *Concepción*'s lower two of her three, filed from x
    # -32.1, at their feet to her stern's line, x -31.29 at 4.95 m and -32.00 at 7.54 (package 90,
    # measured at her landing; old: the frigate's and the 74's)
    assert cut == (path in (FRIGATE, SEVENTY_FOUR, CONCEPCION))
    got = run_js(
        tmp_path,
        {"hull": hull},
        """
        const parts = {gallery: 1, light: 1};
        return {out: P.constants.GALLERY_OUT_M, share: P.constants.LIGHT_SHARE,
                figs: P.hullFigures(d.hull).filter(f => parts[f.part]).map(f =>
                  ({part: f.part, side: f.side, tier: f.tier, band: f.band, pts: f.pts}))};
        """,
    )
    figs = got["figs"]
    out, share = got["out"], got["share"]
    assert (out, share) == (0.75, 0.6)
    for t, (x0, x1, zl, zh) in enumerate(tiers):
        for side, sign in (("starboard", 1), ("larboard", -1)):
            faces = [
                f["pts"]
                for f in figs
                if f["part"] == "gallery" and f["tier"] == t and f["side"] == side
            ]
            assert len(faces) == 5, (t, side)
            box = [q for face in faces for q in face]
            assert min(q[0] for q in box) == pytest.approx(x0, abs=0.01)
            assert max(q[0] for q in box) == pytest.approx(x1, abs=0.01)
            assert min(q[2] for q in box) == pytest.approx(zl, abs=0.01)
            assert max(q[2] for q in box) == pytest.approx(zh, abs=0.01)
            assert all(sign * q[1] > 0.0 for q in box)
            outer = max(abs(q[1]) for q in box)
            for x in (x0, x1):
                for z in (zl, zh):
                    here = form.half_breadth_at(spec, x, z)
                    assert outer >= here + out - 0.01, (t, x, z)
                    if here > 0.0:
                        on = [
                            q
                            for q in box
                            if abs(q[0] - x) < 0.01
                            and abs(q[2] - z) < 0.01
                            and abs(abs(q[1]) - here) < 0.01
                        ]
                        assert on, (t, side, x, z)
    line = [(z, x) for x, z in profile["stern_m"]]
    for b, (zl, zh, n, hb) in enumerate(bands):
        marks = [f["pts"] for f in figs if f["part"] == "light" and f["band"] == b]
        assert len(marks) == n, b
        bay = 2.0 * hb / n
        middles = sorted(0.5 * (min(q[1] for q in m) + max(q[1] for q in m)) for m in marks)
        assert middles == [pytest.approx(-hb + bay * (i + 0.5), abs=0.01) for i in range(n)]
        for m in marks:
            across = max(q[1] for q in m) - min(q[1] for q in m)
            assert across == pytest.approx(share * bay, abs=0.01)
            assert min(q[2] for q in m) == pytest.approx(zl, abs=0.01)
            assert max(q[2] for q in m) == pytest.approx(zh, abs=0.01)
            for x, y, z in m:
                assert abs(y) <= hb + 1e-9
                assert x == pytest.approx(interp(line, z), abs=0.01), (b, x, z)


@needs_node
@pytest.mark.parametrize("path", HEADED)
def test_the_head_lies_on_head_m(tmp_path, path):
    """§6: the knee of the head, HEAD_SIDING_M each side of the middle line (judgement, 0.2 m):
    each of its two sides `head_m`'s points within a millimetre, and `stem_m`'s under them where the
    knee leaves the stem above the water, from the foot of the stem's closure up to the head's top,
    then back to the stem head and down `stem_m`, seen only from its own side; its fore edge in
    strips across it on `head_m` up to the shape's foot; its back in strips across it on `stem_m`.
    At its top, what `form.head` stands there, a plain shape the head's share tall, its top the
    head's, its front on `head_m`: its two sides, and its face across the ship at its middle. Seen
    ahead or astern the head is a strip with the shape on it, not a hairline.

    Old beside new, the mends of the landing. The foot: 0.8 m down on every file, which stood under
    the low line where that reaches the stem higher, the brigs' at -0.44 m, the frigate's at -0.52
    m; the 64's and the razee's unmoved. The schooners' knee, whose top stands 0.85 m under the stem
    head: a wedge filled straight back to the stem head, and its foot starting in the air 0.52 m
    above the water, a step 0.4 m across; now level back to the stem at its top, and on down the
    stem. The back: none, and sky between the block and the stem from abaft the beam (below)."""
    _the_head_as_filed(tmp_path, graph_of(path)["hull"])


@needs_node
@pytest.mark.parametrize("path", HEADED)
def test_a_heads_own_upper_edge_closes_it_where_a_file_gives_one(tmp_path, path):
    """Package 135 (the owner's V-g48): a head whose top does not run level, a beak that rises to
    its tip, filed as `head_top_m`. The same head as the test above has it, but its two sides and
    its back stop at that line on the stem, and close along it to the tip. Every headed ship's, a
    line of three points filed for her in memory; a line that ends short of the tip is joined to it.
    """
    hull = copy.deepcopy(graph_of(path)["hull"])
    knee, stem = hull["profile"]["head_m"], hull["profile"]["stem_m"]
    (tip_x, tip_z), low = knee[-1], min(knee[-1][1], stem[-1][1]) - 0.8
    root = x_at_height(stem, low)
    middle = [root + 0.6 * (tip_x - root), low + 0.5 * (tip_z - low)]
    for end in ([tip_x, tip_z], [tip_x - 0.2, tip_z - 0.02]):
        hull["profile"]["head_top_m"] = [[root, low], middle, end]
        _the_head_as_filed(tmp_path, hull)


def _the_head_as_filed(tmp_path, hull: dict) -> None:
    profile = hull["profile"]
    knee, stem = profile["head_m"], profile["stem_m"]
    word = profile["form"]["head"]
    got = run_js(
        tmp_path,
        {"hull": hull},
        """
        const heads = P.hullFigures(d.hull).filter(f => f.part === 'head');
        const sk = {figures: heads.map(f => Object.assign({kind: 'hull'}, f))};
        const seen = [0, Math.PI].map(facing => {
          const xs = P.project(sk, facing, 0).figures
            .reduce((a, f) => a.concat(f.pts.map(p => p.x)), []);
          return Math.max(...xs) - Math.min(...xs);
        });
        return {share: P.constants.FIGURE_SHARE, siding: P.constants.HEAD_SIDING_M, seen: seen,
                floor: P.formHull(d.hull).fore.low[1],
                head: heads.map(f => ({cls: f.cls || 'knee', side: f.side || null,
                                       outward: f.outward || null, pts: f.pts}))};
        """,
    )
    s = got["siding"]
    assert s == 0.2
    floor = got["floor"]
    assert floor == pytest.approx(hull["stations"][-1][0][1] if floor > -0.8 else -0.8)
    line = [q for q in stem if q[1] < knee[0][1] - 1e-9] + knee
    front = [(x_at_height(line, floor), floor)] + [(x, z) for x, z in line if z > floor + 1e-9]
    top = knee[-1][1]
    back = [(x_at_height(stem, floor), floor)] + [(x, z) for x, z in stem if z > floor + 1e-9]
    over: list = []  # a filed upper edge, tip to stem, less the ends the other two lines have
    if profile.get("head_top_m"):
        edge = [(x, z) for x, z in profile["head_top_m"]]
        low = edge[0][1]
        back = [(x, z) for x, z in back if z < low - 1e-9] + [(x_at_height(stem, low), low)]
        over = [q for q in edge[:0:-1] if q != pytest.approx(tuple(knee[-1]))]
    elif top < stem[-1][1]:  # the schooners': level back from the knee's top, nothing above it
        back = [(x, z) for x, z in back if z < top - 1e-9] + [(x_at_height(stem, top), top)]
        assert max(q[2] for h in got["head"] for q in h["pts"]) == pytest.approx(top, abs=1e-9)
    tall = got["share"] * top
    across, high, half = {
        "figure": (tall / 2, tall, tall / 4),
        "scroll": (tall / 3, tall / 3, s),
    }.get(word, (0.0, 0.0, s))
    shaped = word in ("figure", "scroll")
    foot = top - high
    for side, sign in (("starboard", 1), ("larboard", -1)):
        (plate,) = [h for h in got["head"] if h["cls"] == "knee" and h["side"] == side]
        assert plate["outward"] == [0, sign, 0]
        want = front + over + back[::-1]
        assert len(plate["pts"]) == len(want)
        for q, (x, z) in zip(plate["pts"], want, strict=True):
            assert q == pytest.approx([x, sign * s, z], abs=0.001)
        if not shaped:
            continue
        (shape,) = [h for h in got["head"] if h["cls"] == word and h["side"] == side]
        assert shape["outward"] == [0, sign, 0]
        assert max(q[2] for q in shape["pts"]) == pytest.approx(top, abs=0.001)
        assert min(q[2] for q in shape["pts"]) == pytest.approx(foot, abs=0.001)
        front_x = max(q[0] for q in shape["pts"])
        assert front_x == pytest.approx(x_at_height(knee, top - high / 2), abs=0.001)
        assert front_x - min(q[0] for q in shape["pts"]) == pytest.approx(across, abs=0.001)
        assert all(q[1] == pytest.approx(sign * half) for q in shape["pts"])
    if shaped:
        (face,) = [h for h in got["head"] if h["cls"] == word and h["side"] is None]
        assert max(q[1] for q in face["pts"]) == pytest.approx(half, abs=0.001)
        middle = x_at_height(knee, top - high / 2) - across / 2
        assert all(q[0] == pytest.approx(middle, abs=0.001) for q in face["pts"])

    def strips(cls: str, line: list) -> None:
        drawn = [h["pts"] for h in got["head"] if h["cls"] == cls]
        assert len(drawn) == len(line) - 1, cls
        for strip, (a, b) in zip(drawn, zip(line, line[1:], strict=False), strict=True):
            want = [[a[0], -s, a[1]], [b[0], -s, b[1]], [b[0], s, b[1]], [a[0], s, a[1]]]
            assert flat_pts(strip) == pytest.approx(flat_pts(want), abs=0.001), cls

    on_knee = [(x, z) for x, z in front if z <= foot + 1e-9]
    if shaped and on_knee[-1][1] < foot - 1e-9:
        on_knee.append((x_at_height(knee, foot), foot))
    if not shaped:
        on_knee += [*over, back[-1]]
    strips("strip", on_knee)
    strips("strip back", back)
    # seen ahead and astern: the knee's breadth at least, the shape's at the most
    for breadth in got["seen"]:
        assert 2 * s - 1e-6 <= breadth <= 2 * half + 1e-6


@needs_node
@pytest.mark.parametrize("path", HEADED)
def test_no_sky_shows_between_the_head_and_the_stem_from_abaft_the_beam(tmp_path, path):
    """The block's sides stand off the stem by HEAD_SIDING_M. Seen from abaft the beam, with no back
    to it, the sky showed between the near side and the stem: old, a sliver up to 0.09 m2 at 105
    degrees on the 64, 0.09 m2 at 135 on the schooners, 0.03 m2 on the frigate and the brigs, 0.02
    m2 on the razee (measured at 15-degree steps, the hull's figures alone). Now every point across
    that gap, up the stem from the water to the knee's top, is inside a drawn figure.

    A head whose upper edge is filed (`head_top_m`, the xebecs'; package 135, V-g48) meets her stem
    at that edge's root, and over it there is sky, as her sheet has it: old, a wedge closed level
    from her beak's tip, 2.09 m, back to her stem; now up to 1.50 m."""
    hull = graph_of(path)["hull"]
    profile = hull["profile"]
    top = min((profile.get("head_top_m") or profile["head_m"][-1:])[0][1], profile["stem_m"][-1][1])
    samples = [
        [x_at_height(profile["stem_m"], z), z]
        for z in (0.05 + (top - 0.1) * i / 24.0 for i in range(25))
    ]
    got = run_js(
        tmp_path,
        {"hull": hull, "samples": samples},
        """
        const figs = P.hullFigures(d.hull).filter(f => f.part !== 'outline');
        const sk = {figures: figs.map(f => Object.assign({kind: 'hull'}, f))};
        function winding(pt, poly) {
          let w = 0;
          for (let i = 0; i < poly.length; i++) {
            const a = poly[i], b = poly[(i + 1) % poly.length];
            const c = (b.x - a.x) * (pt.y - a.y) - (pt.x - a.x) * (b.y - a.y);
            if (a.y <= pt.y) { if (b.y > pt.y && c > 0) w++; }
            else if (b.y <= pt.y && c < 0) w--;
          }
          return w;
        }
        const open = [];
        [105, 120, 135, 150, 210, 225, 240, 255].forEach(deg => {
          const f = deg * Math.PI / 180, sign = deg < 180 ? 1 : -1;
          const proj = P.makeProjector(f, 0);
          const drawn = P.project(sk, f, 0).figures;
          d.samples.forEach(([x, z]) => {
            const pt = proj([x, sign * 0.1, z]);
            if (!drawn.some(g => winding(pt, g.pts) !== 0)) open.push([deg, x, z]);
          });
        });
        return open;
        """,
    )
    assert got == []


@needs_node
@pytest.mark.parametrize("path", PROFILED)
def test_nothing_is_drawn_below_the_drawn_depth(tmp_path, path):
    """§6: each station drawn down to D(x) = max(0.8 m, its half-breadth at the water x tan 20
    deg), no deeper than the hull, and no point of any of the hull's figures below that,
    straight between the stations under the water and 0.8 m at the stern's and the stem's lines
    and beyond them (the head); so no cut edge comes out of the water heeled 19.5 degrees either
    way."""
    hull = graph_of(path)["hull"]
    stations = hull["stations"]
    aft, fore = stations[0], stations[-1]
    line = [(x_at_height(aft, -0.8), -0.8)]
    line += [(s[0][0], drawn_floor(s)) for s in stations[1:-1] if s[0][1] < 0.0]
    line += [(x_at_height(fore, -0.8), -0.8)]
    got = run_js(
        tmp_path,
        {"hull": hull},
        """
        const figs = P.hullFigures(d.hull);
        const sk = {figures: figs.map(f => Object.assign({kind: 'hull'}, f))};
        const heeled = [0.34, -0.34].map(h => P.project(sk, Math.PI / 2, h, {underwater: 'solid'})
          .figures.filter(f => f.part === 'bottom').map(f => Math.min(...f.pts.map(p => p.y))));
        return {lows: P.formHull(d.hull).mid.map(s => [s.x, s.low[1]]),
                pts: figs.map(f => [f.part, f.pts]), heeled: heeled};
        """,
    )
    floors = {s[0][0]: drawn_floor(s) for s in stations[1:-1]}
    for x, z in got["lows"]:
        assert z == pytest.approx(floors[x], abs=0.001), x
    deepest = max(
        0.8,
        max(interp([(p[1], p[2]) for p in s], 0.0) for s in stations[1:-1] if s[0][1] < 0.0)
        * math.tan(UNDERWATER_HEEL),
    )
    assert min(z for _x, z in line) == pytest.approx(-deepest, abs=0.001)
    widest = max(b[1] for b in hull["profile"]["breadth_m"])
    # the 64's 2.4 m; the smack's the least, 0.8 m, her half-breadth's a little under it
    assert deepest == pytest.approx(max(0.8, widest * math.tan(UNDERWATER_HEEL)), abs=0.005)
    below = [
        (part, q) for part, pts in got["pts"] for q in pts if q[2] < interp(line, q[0]) - 0.001
    ]
    assert below == []
    for bottoms in got["heeled"]:
        assert bottoms and min(bottoms) >= -1e-6  # the cut stays under the sea line


FOOT_SORTED = """
    const sk = P.buildSkeleton(d.graph, null);
    const hull = sk.figures.filter(f => f.kind === 'hull');
    const views = [['to leeward', Math.PI / 2, 0], ['heeled 10 toward', Math.PI / 2, 0.1745],
                   ['heeled 20 toward', Math.PI / 2, 0.349],
                   ['heeled 30 toward', Math.PI / 2, 0.5236],
                   ['heeled 10 from windward', 3 * Math.PI / 2, 0.1745],
                   ['on the quarter', 3 * Math.PI / 4, 0], ['on the bow', Math.PI / 4, 0.1745]];
    const out = [];
    sk.figures.filter(f => f.kind === 'spar' && f.piece === 'foot').forEach(foot => {
      const rest = sk.figures.find(f => f.kind === 'spar' && f.id === foot.id && f !== foot);
      const x = foot.pts[0][0];
      const reach = f => {
        const xs = f.pts.map(p => p[0]);
        return Math.min(...xs) <= x && x <= Math.max(...xs);
      };
      views.forEach(([name, facing, heel]) => {
        const proj = P.makeProjector(facing, heel);
        const depth = f => P.sortDepth(f, proj);  // the depth the painter sorts it at
        const near = Math.sin(facing) > 0 ? 'starboard' : 'larboard';
        const far = near === 'starboard' ? 'larboard' : 'starboard';
        const strips = side => hull.filter(f => f.part === 'side' && f.side === side && reach(f))
          .map(depth);
        // a deck strip's height at the foot's x, between its two ends (level across the ship)
        const heightAt = f => {
          const xs = f.pts.map(p => p[0]), lo = Math.min(...xs), hi = Math.max(...xs);
          const end = e => {
            const at = f.pts.filter(p => Math.abs(p[0] - e) < 1e-9);
            return at.reduce((s, p) => s + p[2], 0) / at.length;
          };
          return hi - lo < 1e-9 ? end(lo) : end(lo) + ((end(hi) - end(lo)) * (x - lo)) / (hi - lo);
        };
        const decks = hull.filter(f => f.part === 'deck' && reach(f) &&
          Math.abs(heightAt(f) - foot.pts[0][2]) < 0.05).map(depth);
        out.push({id: foot.id, view: name, foot: depth(foot), near: strips(near),
                  far: strips(far), decks: decks, top: foot.pts[1][2],
                  rest: [rest.pts[0], rest.sortAt, foot.pts[0], rest.pts[1]]});
      });
    });
    return out;
"""


@needs_node
@pytest.mark.parametrize("path", PROFILED)
def test_a_lower_masts_foot_is_sorted_behind_the_near_side(tmp_path, path):
    """§6: a lower mast's foot, from its deck up to the top of the side there, is drawn before
    (behind) the near side's strip at its x, and after the deck it stands on and the far side:
    abeam to leeward, heeled 10, 20 and 30 degrees toward the viewer, from windward heeled 10,
    on the quarter and on the bow. The rest of the mast is sorted at the whole mast's middle, as
    the mast was. The lugger's mizen is stepped abaft her deck's after end (x -8.70 against -8.27),
    on the deck's height held there, and so stands on no drawn strip of it; her round stern is so
    narrow there that heeled 20 and 30 degrees toward the viewer its foot comes nearer than her near
    side, 0.22 m at 20 degrees, and is drawn over it: recorded, for the owner's eye.

    The deck it stands on is the deck strip over its x whose height there, along the strip, is the
    foot's within 0.05 m. Package 90, the xebec (the lead's nudge 178, item 3): her deck at her
    side climbs aft, 0.68 m over the 4.06 m about her mizzen, so the ends of the strip under her
    mizzen's foot stand 0.10 and 0.13 m from its height, and the rule that asked for an end within
    0.05 m of it (a deck near level over a strip) found no deck under it. A mast stepped on no deck
    finds none, as before."""
    graph = graph_of(path)
    profile = graph["hull"]["profile"]
    got = run_js(tmp_path, {"graph": graph}, FOOT_SORTED)
    assert {g["id"] for g in got} == {s["id"] for s in graph["spars"] if s["class"] == "mast"}
    for g in got:
        where = (g["id"], g["view"])
        assert g["near"] and g["far"], where
        narrow = (path, g["id"]) == (LUGGER, "mizen.mast") and g["view"] in (
            "heeled 20 toward",
            "heeled 30 toward",
        )
        if not narrow:
            assert max(g["near"]) < g["foot"] - 1e-3, where  # the near side painted over it
        assert min(g["far"]) > g["foot"] + 1e-3, where
        if (path, g["id"]) != (LUGGER, "mizen.mast"):
            assert g["decks"] and min(g["decks"]) > g["foot"] + 1e-3, where  # it stands on its deck
        cut, sort_at, foot, head = g["rest"]
        assert cut[2] == pytest.approx(g["top"])
        assert cut[2] == pytest.approx(interp(profile["rail_m"], foot[0]), abs=1e-6)
        assert sort_at == pytest.approx([(foot[i] + head[i]) / 2 for i in range(3)])


@needs_node
@pytest.mark.parametrize("path", [p for p in PROFILED if p != LUGGER])
def test_the_head_and_the_galleries_stay_inside_the_fixed_frame_across_states(tmp_path, path):
    """The fixed frame (spec M3 §9 item 14) holds the hull as drawn: furled, under plain sail,
    and with the topgallant masts sent down, the bounds are the same in each view, and the head,
    the galleries and the lights stand inside them, where the file has any. (Braced to their
    limits, the 64's yards move the frame on the quarter at 135 degrees, in the viewer before
    package 75 too: the rig's, not the hull's. So on the lugger, with no head and no gallery, whose
    topsail's hoist moves her bounds 0.78 m set against furled, on her lines or with no profile
    alike: left out here.)"""
    ship = make_ship(path)
    furled = ship_state(ship)
    for sid in ship.groups["plain sail"]:
        ship.sails[sid].state = SailState.SET
    plain = ship_state(ship)
    for spar in ship.spars.values():
        if spar.cls == "topgallant_mast":
            spar.sent_down = True
    struck = ship_state(ship)
    got = run_js(
        tmp_path,
        {"states": [furled, plain, struck]},
        """
        const parts = {head: 1, gallery: 1, light: 1};
        return [0, Math.PI / 2, 3 * Math.PI / 4, Math.PI].map(facing => d.states.map(st => {
          const sc = P.project(P.buildSkeleton(st.graph, st.snap), facing, 0);
          const b = sc.bounds;
          const these = sc.figures.filter(f => parts[f.part]);
          const outside = these.filter(f => f.pts.some(p =>
            p.x < b.minX - 1e-9 || p.x > b.maxX + 1e-9 || p.y < b.minY - 1e-9));
          return {bounds: b, outside: outside.length, parts: these.length};
        }));
        """,
    )
    for view in got:
        first = view[0]["bounds"]
        for state in view:
            assert state["bounds"] == pytest.approx(first, abs=1e-9)
            assert state["outside"] == 0
            assert (state["parts"] > 0) == (path not in RIGHTLY_WITHOUT["head"])


UNDER_THE_WATER = """
    const sk = P.buildSkeleton(d.graph, null);
    const out = {default: P.constants.UNDERWATER};
    [0, 0.17].forEach(heel => {
      [null, 'hidden', 'faint', 'solid'].forEach(way => {
        const sc = way ? P.project(sk, Math.PI / 2, heel, {underwater: way})
                       : P.project(sk, Math.PI / 2, heel);
        const hull = sc.figures.filter(f => f.kind === 'hull');
        const ys = fs => fs.reduce((a, f) => a.concat(f.pts.map(p => p.y)), []);
        const over = ys(hull.filter(f => !f.under)), under = ys(hull.filter(f => f.under));
        out[heel + ' ' + (way || 'default')] = {
          n: hull.length, nUnder: hull.filter(f => f.under).length,
          overMax: Math.max(...over), underMin: under.length ? Math.min(...under) : null,
          bounds: sc.bounds, all: JSON.stringify(sc.figures)};
      });
    });
    try {
      P.project(sk, 0, 0, {underwater: 'murky'});
      out.error = null;
    } catch (e) {
      out.error = String(e.message);
    }
    return out;
"""


@needs_node
@pytest.mark.parametrize("case", [*PROFILED, f"{FRIGATE}{BARE}"])
def test_the_hull_below_the_water_is_drawn_three_ways_hidden_by_default(tmp_path, case):
    """§6, §19.1 item 16 (the owner's, on the sheets): `project`'s `underwater` draws a hull with a
    profile below the water hidden by the sea (UNDERWATER, proposed, the default: nothing of it
    under the sea line), faint (the part under the line marked `under`, all of it there), or
    solid (as its strips stand, down to the drawn depth); upright and heeled, the bounds the same
    three ways. A hull with no profile is drawn as before whichever is asked."""
    graph = graph_of_case(case)
    got = run_js(tmp_path, {"graph": graph}, UNDER_THE_WATER)
    assert got["default"] == "hidden"
    assert got["error"] and "murky" in got["error"]
    for heel in ("0", "0.17"):
        ways = {w: got[f"{heel} {w}"] for w in ("default", "hidden", "faint", "solid")}
        assert ways["default"]["all"] == ways["hidden"]["all"]
        for w in ways.values():
            assert w["bounds"] == pytest.approx(ways["solid"]["bounds"], abs=1e-9)
        if "profile" not in graph["hull"]:
            assert ways["hidden"]["all"] == ways["faint"]["all"] == ways["solid"]["all"]
            continue
        assert ways["hidden"]["nUnder"] == 0 and ways["hidden"]["overMax"] <= 1e-9
        assert ways["faint"]["nUnder"] > 0 and ways["faint"]["overMax"] <= 1e-9
        assert ways["faint"]["underMin"] >= -1e-9
        # drawn down 2.45 m on the 64, and 0.8 m at the least
        assert ways["solid"]["nUnder"] == 0 and ways["solid"]["overMax"] > 0.75


# How many of a round stern's lights are drawn seen from abeam, upright: the bilander's (package
# 75, B4), the first committed round stern with lights, measured at her landing. The near
# quarter's light is seen from abeam (and from 60 degrees off her bow), her middle one from 105
# degrees and all three from 135; from ahead, none. A transom's lights are seen edge on abeam,
# none drawn. The cause, measured again with her counter drawn to its half-breadths (the lead's
# ruling (11) of 2026-11-09, `form.stern.counter_hb_m`): the viewer faces a round stern's light
# by its place in its band (client/projection.js, `lightFigures`: outward (-1, y/hb, 0), her
# outer two 34 degrees outboard of aft), not by the drawn face it lies on, so the count is the
# same, 0, 1, 1, 2, 3 and 3 at 0, 60, 90, 105, 135 and 180 degrees, on the counter as on the
# closure before it; the row stays, its cause the viewer's rule (for the lead).
LIGHTS_SEEN_ABEAM = {BILANDER: 1}


@needs_node
@pytest.mark.parametrize("path", LIT)
def test_the_stern_lights_are_seen_only_from_abaft_the_transom(tmp_path, path):
    """The lights are marks on the transom's after face (no opening): drawn seen from astern and
    on the quarter, not from ahead, where the face's back stands above the bow, nor abeam, where
    it is seen edge on. On a round stern they lie on the curve of her counter, and the near
    quarter's is seen from abeam (`LIGHTS_SEEN_ABEAM`)."""
    graph = graph_of(path)
    n = sum(band[2] for band in graph["hull"]["profile"]["form"]["stern"]["lights_m"])
    got = run_js(
        tmp_path,
        {"graph": graph},
        """
        const sk = P.buildSkeleton(d.graph, null);
        return [0, Math.PI / 2, 3 * Math.PI / 4, Math.PI].map(facing =>
          P.project(sk, facing, 0).figures.filter(f => f.part === 'light').length);
        """,
    )
    round_stern = graph["hull"]["profile"]["form"]["stern"]["type"] == "round"
    assert round_stern == (path in LIGHTS_SEEN_ABEAM)
    assert got == [0, LIGHTS_SEEN_ABEAM.get(path, 0), n, n]


# The views the review drew (heel positive lowers the starboard side, toward a viewer at pi/2)
FACES_SEEN = """
    const hull = P.hullFigures(d.hull);
    const sk = {figures: hull.map(f => Object.assign({kind: 'hull'}, f))};
    const views = {abeam: [Math.PI / 2, 0], toward10: [Math.PI / 2, 0.1745],
                   toward20: [Math.PI / 2, 0.349], away10: [Math.PI / 2, -0.1745],
                   ahead: [0, 0], astern: [Math.PI, 0], quarter: [3 * Math.PI / 4, 0],
                   bow: [Math.PI / 4, 0.1745]};
    const out = {hull: hull.filter(f => d.parts.includes(f.part)).map(f =>
      ({part: f.part, side: f.side || null, deck: f.deck || null, pts: f.pts}))};
    Object.keys(views).forEach(name => {
      const [facing, heel] = views[name];
      out[name] = P.project(sk, facing, heel, {underwater: 'solid'}).figures
        .filter(f => d.parts.includes(f.part)).map(f => [f.part, f.side || null, f.deck || null]);
    });
    return out;
"""


@needs_node
@pytest.mark.parametrize(("path", "builder"), DRAWN_BY)
def test_wales_and_bands_are_drawn_only_on_the_outside_of_the_side(tmp_path, path, builder):
    """A wale or a port band is on the outside of the side (§6): seen from the far side's inboard,
    over the near rail as the ship heels toward the viewer (the page's lee view), it is not drawn
    on the far bulwark's inner face. Heeled 10 and 20 degrees toward the viewer abeam, no far
    (larboard) wale or band is drawn; abeam upright, every near one; ahead and astern, both
    sides' where the side's flare turns them to the viewer."""
    hull = hull_of(path, builder)
    got = run_js(tmp_path, {"hull": hull, "parts": ["wale", "band"]}, FACES_SEEN)
    near = [f for f in got["hull"] if f["side"] == "starboard"]
    assert near and len(near) == len(got["hull"]) / 2
    for view in ("toward10", "toward20", "abeam"):
        sides = [side for _part, side, _deck in got[view]]
        assert "larboard" not in sides, view
    assert len(got["abeam"]) == len(near)
    for view in ("ahead", "astern"):
        assert {side for _part, side, _deck in got[view]} == {"starboard", "larboard"}, view


# Each file's tiers cut in the side, each port's middle below the rail: the frigate's forecastle
# ports stand 0.31 m over it, and the lugger and the smack file no ports; the *Neufchatel*'s one
# tier, her highest port's middle 0.34 m under her rail (measured at her landing, B2); the
# bilander's one tier, the armed fit's ports cut in her waist bulwark, her highest port's middle
# 0.17 m under her rail (measured at her landing, B4); the 74's three, as the 64's, her
# quarterdeck's highest port's middle 0.30 m under her rail, her forecastle's and her poop's places
# 0.31 m over it (measured at her step 4, B7); the *Diana*'s none drawn, her one tier holding her
# eleven ports cut in the side and the 1817 fit's place over the rail, its middle 0.28 m over it
# (measured at her landing, package 90: `BAND_UNDRAWN`, a recorded departure); the *Concepción*'s
# five, her three gun decks' tiers and her quarterdeck's and forecastle's ports cut in her side,
# none for her poop's places over the rail (measured at her landing, package 90; old: no row)
TIERS_IN_THE_SIDE = {
    SIXTY_FOUR: {"lower", "upper", "quarterdeck"},
    RAZEE: {"upper", "quarterdeck", "forecastle"},
    FRIGATE: {"upper", "quarterdeck"},
    BRIG: {"upper"},
    MERCHANT_BRIG: {"upper"},
    CUTTER: {"upper"},
    LUGGER: set(),
    SMACK: set(),
    SCHOONER: {"upper"},
    PRIVATEER: {"upper"},
    NEUFCHATEL: {"upper"},
    BILANDER: {"upper"},
    SEVENTY_FOUR: {"lower", "upper", "quarterdeck"},
    DIANA: set(),  # BAND_UNDRAWN
    CONCEPCION: {"lower", "middle", "upper", "quarterdeck", "forecastle"},
    # package 90 (measured on her files, 2026-11-20): the trader files no ports; the guarda-costa's
    # four a side are cut in her waist bulwark, each port's middle under her rail
    TARTANE: set(),
    COASTGUARD_TARTANE: {"upper"},
    # package 90, the xebec (measured on her files, 2026-12-10): her nine ports a side cut in her
    # side, each port's middle under her rail; the trader's profile is the King's, her ports cut
    XEBEC: {"upper"},
    MERCHANT_XEBEC: {"upper"},
    # package 90, the polacre (measured on her files, 2026-12-10): one hull pierced for every fit,
    # her waist's ports and her quarterdeck's cut in her side, each port's middle 0.87 and 1.00 m
    # under her rail, the trader's shut and empty
    POLACRE: {"upper", "quarterdeck"},
    POLACRE_OF_WAR: {"upper", "quarterdeck"},
}


@needs_node
@pytest.mark.parametrize(("path", "builder"), DRAWN_BY)
def test_each_tier_of_ports_cut_in_the_side_is_drawn_as_a_band(tmp_path, path, builder):
    """§6's port bands (PORT_BANDS, the owner's to keep): a deck's strake of ports is drawn where
    its ports are cut in the side, each port's middle below the rail; not where the guns fire over
    the rail. The 64's lower, upper and quarterdeck tiers (1407F cuts all three in her side; her
    foremost quarterdeck port reaches 2 cm over the rail), none for her forecastle's and
    roundhouse's carronades, whose middles stand 0.3 m over it; the razee's three; the eight's as
    their files have them (`TIERS_IN_THE_SIDE`)."""
    hull = hull_of(path, builder)
    profile = hull["profile"]
    got = run_js(tmp_path, {"hull": hull, "parts": ["band"]}, FACES_SEEN)
    drawn = {f["deck"] for f in got["hull"]}
    want = TIERS_IN_THE_SIDE[path]
    assert drawn == want
    for word, ports in (profile.get("ports_m") or {}).items():
        depth = profile["port_size_m"][word][1]
        over = [z + depth / 2 - interp(profile["rail_m"], x) for x, z, _hb in ports]
        assert (max(over) <= 0.0) == (word in want), (word, max(over))


# How far inside the drawn side the straight chord between a band's two heights stood at its worst,
# metres, read at each end from the band's own corners: what drew the comb along the wale and the
# port bands from ahead and astern, plainest on the frigate-36; the *Neufchatel*'s, her port band
# alone (no wale filed), 0.001 m (measured at her landing, B2); the bilander's, her wale's after end
# at x -10.0 where her round counter turns in, 0.103 m (measured at her review, 2026-11-08, her wale
# hung 33 px under the drawn rail; 0.250 at her landing, B4, the band 0.17 m lower); the 74's, her
# main wale's after end at x -13.35, 0.089 m (measured at her step 4, B7); the *Concepción*'s, her
# lower tier's band at its after end, x -28.77, beside the closure to her stern, 0.273 m (measured
# at her landing, package 90, before and after the viewer's mend of that closure, nudge 103, which
# brought the band's corners onto her side there; old: no row)
CHORD_OFF_THE_SIDE_M = {
    FRIGATE: 0.613,
    RAZEE: 0.109,
    BRIG: 0.101,
    MERCHANT_BRIG: 0.101,
    SIXTY_FOUR: 0.095,
    CUTTER: 0.030,
    SMACK: 0.017,
    SCHOONER: 0.009,
    PRIVATEER: 0.009,
    LUGGER: 0.005,
    NEUFCHATEL: 0.001,
    BILANDER: 0.103,
    SEVENTY_FOUR: 0.089,
    CONCEPCION: 0.273,
    DIANA: 0.004,
    # package 90, the tartane, her wale and (the guarda-costa's) her port band: measured on her
    # files (2026-11-20)
    TARTANE: 0.032,
    COASTGUARD_TARTANE: 0.032,
    # package 90, the xebec, her port band's fore end at x 10.20, where her bow begins to turn in:
    # measured on her files (2026-12-10), the trader's the King's, one hull
    XEBEC: 0.109,
    MERCHANT_XEBEC: 0.109,
    # package 90, the polacre: old, her two port bands and no wale, 0.0002 m (measured on her
    # files, 2026-12-10); new, her wale (the owner's P-8) at its after end, x -12.0 where her side
    # turns in to the transom, 0.0356 m on the trader and 0.0312 on the polacre of war, her port
    # bands still 0.0002 (measured on her files, 2026-12-12)
    POLACRE: 0.036,
    POLACRE_OF_WAR: 0.031,
}
BANDS = """
    const H = P.formHull(d.hull);
    return P.hullFigures(d.hull).filter(f => f.part === 'wale' || f.part === 'band').map(f => {
      const n = f.pts.length;
      const y = p => Math.abs(p[1]);
      let off = 0;
      const steps = [];
      // along each of the polygon's two ends, between its corners there
      for (let i = 0; i < n; i++) {
        const a = f.pts[i], b = f.pts[(i + 1) % n];
        if (Math.abs(a[0] - b[0]) > 1e-9) continue;
        // package 90 (nudge 97): two corners at one height are a step of the end, with no height
        // between them to follow: the side's just under the lower and just over the upper
        if (Math.abs(a[2] - b[2]) <= 1e-9) {
          const [lo, hi] = a[2] < b[2] ? [a, b] : [b, a];
          steps.push({x: a[0], z: lo[2], lo: y(lo), hi: y(hi),
                      under: H.hbAt(a[0], lo[2] - 1e-6), over: H.hbAt(a[0], hi[2] + 1e-6)});
          continue;
        }
        for (let k = 1; k < 8; k++) {
          const t = k / 8, z = a[2] + (b[2] - a[2]) * t;
          off = Math.max(off, Math.abs(H.hbAt(a[0], z) - (y(a) + (y(b) - y(a)) * t)));
        }
      }
      // the chord from each end's lowest corner to its highest
      let chord = 0;
      [Math.min(...f.pts.map(p => p[0])), Math.max(...f.pts.map(p => p[0]))].forEach(x => {
        const end = f.pts.filter(p => Math.abs(p[0] - x) < 1e-9).sort((p, q) => p[2] - q[2]);
        const lo = end[0], hi = end[end.length - 1];
        for (let k = 1; k < 20; k++) {
          const t = k / 20, z = lo[2] + (hi[2] - lo[2]) * t;
          const d_ = H.hbAt(x, z) - (y(lo) + (y(hi) - y(lo)) * t);
          if (Math.abs(d_) > Math.abs(chord)) chord = d_;
        }
      });
      return {part: f.part, side: f.side, pts: f.pts, outward: f.outward, off: off, chord: chord,
              steps: steps, hb: f.pts.map(p => H.hbAt(p[0], p[2]))};
    });
"""


def area_vector(pts: list) -> list[float]:
    """A polygon's area vector, the sum over its edges about its first point, doubled."""
    total = [0.0, 0.0, 0.0]
    p0 = pts[0]
    for a, b in zip(pts[1:], pts[2:], strict=False):
        u = [a[i] - p0[i] for i in range(3)]
        v = [b[i] - p0[i] for i in range(3)]
        total[0] += u[1] * v[2] - u[2] * v[1]
        total[1] += u[2] * v[0] - u[0] * v[2]
        total[2] += u[0] * v[1] - u[1] * v[0]
    return total


def unit(n: list) -> list[float]:
    size = math.hypot(*n)
    return [c / size for c in n]


def _the_steps_are_the_sides(steps: list[dict]) -> None:
    """Each step of a band's end is one of the side's: its lower corner the side just under it, its
    upper the side just over it, and the two more than a centimetre apart."""
    for st in steps:
        assert st["lo"] == pytest.approx(st["under"], abs=1e-4), st
        assert st["hi"] == pytest.approx(st["over"], abs=1e-4), st
        assert abs(st["hi"] - st["lo"]) > 0.01, st


@needs_node
@pytest.mark.parametrize("path", PROFILED)
def test_a_band_follows_the_drawn_side_between_its_two_heights(tmp_path, path):
    """The lead's point 10. Each wale and port band's two ends follow the drawn side from its lower
    height to its upper, through every height its strip's stations have a point at, each corner on
    the side and the side within 2 mm between them (straight in x and z between stations, a hair
    off that beside a closure). Old beside new, the straight chord's worst off the side:
    `CHORD_OFF_THE_SIDE_M`, the frigate's 0.613 m at x -21.88 to 2 mm. The polygons run to 25
    points. Package 90 (nudge 97): where the side itself steps (a closure's line running level,
    a counter's knuckle), an end steps with it, two corners at one height, the side's just under
    the lower and just over the upper; no committed file's band or wale steps (measured)."""
    hull = graph_of(path)["hull"]
    got = run_js(tmp_path, {"hull": hull}, BANDS)
    assert got
    assert max(len(f["pts"]) for f in got) > 4
    worst_chord = 0.0
    for f in got:
        sign = 1.0 if f["side"] == "starboard" else -1.0
        for p, hb in zip(f["pts"], f["hb"], strict=True):
            assert sign * p[1] == pytest.approx(hb, abs=1e-9)
        assert f["off"] <= 0.002, (f["part"], f["pts"][0])
        _the_steps_are_the_sides(f["steps"])
        worst_chord = max(worst_chord, abs(f["chord"]))
    assert worst_chord == pytest.approx(CHORD_OFF_THE_SIDE_M[path], abs=0.002)
    # its ends share its stations: every served point of a station within a band's heights at that
    # station's x is a corner of it
    corners = {(round(p[0], 6), round(p[2], 6)) for f in got for p in f["pts"]}
    for f in got:
        for x in {p[0] for p in f["pts"]}:
            end = [p[2] for p in f["pts"] if p[0] == x]
            for station in hull["stations"][1:-1]:
                if station[0][0] != x:
                    continue
                for _x, z, _hb in station:
                    if min(end) + 1e-6 < z < max(end) - 1e-6:
                        assert (round(x, 6), round(z, 6)) in corners, (x, z)


@needs_node
@pytest.mark.parametrize("path", PROFILED)
def test_a_bands_face_is_taken_from_the_whole_of_it(tmp_path, path):
    """`faceOut` reads a polygon of more points than four and not flat: its `outward` is the whole
    polygon's area vector, away from the middle line on its side, and on four points the cross of
    the diagonals as it was. Reading only the first four corners of a longer band would tilt it to
    the station at its fore end."""
    got = run_js(tmp_path, {"hull": graph_of(path)["hull"]}, BANDS)
    longer = 0
    for f in got:
        sign = 1.0 if f["side"] == "starboard" else -1.0
        whole = unit(area_vector(f["pts"]))
        assert sign * f["outward"][1] > 0.0, f["pts"][0]
        turned = 1.0 if sign * whole[1] > 0.0 else -1.0
        assert unit(f["outward"]) == pytest.approx([turned * c for c in whole], abs=1e-9)
        longer += len(f["pts"]) > 4
    assert longer > 0


@needs_node
def test_a_face_of_any_number_of_points_turns_as_its_area_does(tmp_path):
    """`faceOut` on its own: four points, the diagonals' cross; a triangle cut from four, by one
    corner twice; a bent face whose first four corners lean one way and the whole of it the other,
    the whole of it; away from the middle line by `sign`, and up with no sign."""
    quad = [[0, 1, 0], [1, 1, 0], [1, 1.2, 1], [0, 1.2, 1]]
    cut = [[0, 1, 0], [1, 1, 0], [1, 1.2, 1], [1, 1.2, 1]]
    # a band with an end of several heights: its first corners run in, the rest of it out
    bent = [
        [0, 3, 0],
        [2, 2.9, 0],
        [2, 2.8, 0.2],
        [2, 2.75, 0.4],
        [2, 3.6, 2],
        [0, 3.8, 2],
        [0, 3.2, 1],
    ]
    flat = [[0, 2, 1], [1, 2, 1], [1, -2, 1], [0, -2, 1]]
    got = run_js(
        tmp_path,
        {"quad": quad, "cut": cut, "bent": bent, "flat": flat},
        """
        return {quad: P.faceOut(d.quad, 1), quadPort: P.faceOut(d.quad, -1),
                cut: P.faceOut(d.cut, 1), bent: P.faceOut(d.bent, 1), flat: P.faceOut(d.flat, 0),
                flatRev: P.faceOut(d.flat.slice().reverse(), 0)};
        """,
    )
    (ax, ay, az), (bx, by, bz) = (
        [quad[2][i] - quad[0][i] for i in range(3)],
        [quad[3][i] - quad[1][i] for i in range(3)],
    )
    diagonals = [ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx]
    turned = 1 if diagonals[1] > 0 else -1
    assert unit(got["quad"]) == pytest.approx([c * turned for c in unit(diagonals)])
    assert got["quad"][1] > 0.0 > got["quadPort"][1]
    assert got["cut"][1] > 0.0
    whole = unit(area_vector(bent))
    assert got["bent"][1] > 0.0
    assert unit(got["bent"]) == pytest.approx([c * (1 if whole[1] > 0 else -1) for c in whole])
    assert got["flat"][2] > 0.0 and got["flatRev"][2] > 0.0


@needs_node
@pytest.mark.parametrize("path", PROFILED)
def test_the_bands_stand_inside_the_hulls_own_extent_so_the_view_does_not_rescale(tmp_path, path):
    """The band's mend moves pictures and no behaviour: every view's bounds are those of the hull's
    other figures alone, with or without the bands, and of the full frame."""
    graph = graph_of(path)
    got = run_js(
        tmp_path,
        {"graph": graph},
        """
        const hull = P.hullFigures(d.graph.hull);
        const tag = fs => ({figures: fs.map(f => Object.assign({kind: 'hull'}, f))});
        const rest = hull.filter(f => f.part !== 'wale' && f.part !== 'band');
        return [0, Math.PI / 4, Math.PI / 2, 3 * Math.PI / 4, Math.PI, 5 * Math.PI / 4].map(f =>
          [0, 0.17, -0.17].map(h => [P.project(tag(hull), f, h, {underwater: 'solid'}).bounds,
                                     P.project(tag(rest), f, h, {underwater: 'solid'}).bounds]));
        """,
    )
    for view in got:
        for whole, without in view:
            assert whole == pytest.approx(without, abs=1e-9)


@needs_node
@pytest.mark.parametrize(("path", "builder"), DRAWN_BY)
def test_a_deck_is_drawn_only_where_its_top_is_seen(tmp_path, path, builder):
    """A deck strip's top faces up (`outward`): it is drawn only where the viewer sees that face,
    so a deck rising aft is not painted through the counter on the quarter, nor one heeled away
    through the near side. Heeled toward the viewer every deck strip is drawn; heeled away, and
    abeam upright (edge on), none; on the quarter only the strips whose top faces aft."""
    hull = hull_of(path, builder)
    got = run_js(tmp_path, {"hull": hull, "parts": ["deck"]}, FACES_SEEN)
    decks = got["hull"]
    assert decks
    assert len(got["toward10"]) == len(got["toward20"]) == len(decks)
    assert got["away10"] == [] and got["abeam"] == []
    falling_aft = 0
    for f in decks:  # the strip's x ends and its heights there
        (xa, _ya, za), (xb, _yb, zb) = f["pts"][0], f["pts"][1]
        falling_aft += zb > za + 1e-9 and xb > xa
    assert 0 < len(got["quarter"]) == falling_aft < len(decks)


@needs_node
@pytest.mark.parametrize(("path", "builder"), DRAWN_BY)
def test_where_a_deck_ends_over_another_a_bulkhead_closes_the_space_between(
    tmp_path, path, builder
):
    """Where a deck ends with another running on under it, a face across the ship closes the
    space (§6's `bulkhead`; judgement, derived from `decks_m` and `rail_m`): at the deck's end,
    from the deck below up to the top of the side there, on the drawn side at each height. The
    64's roundhouse front, quarterdeck breast and forecastle's after end; the razee's breast and
    forecastle. So dead ahead the space under her quarterdeck and roundhouse is not seen through,
    and on the quarter her forecastle deck is not seen through its after end. The frigate's breast
    and forecastle, as the razee's but for her roundhouse; the bilander's breast, her raised
    quarterdeck's fore end at x -4.29 over her flush upper deck, from 1.02 m up to her rail's 2.49
    (package 75, B4, measured at her landing); the 74's as the 64's, her poop's front at x -14.40
    from 5.50 m to her rail's 7.40, her quarterdeck's breast at x -1.52 from 3.19 to 5.19 and her
    forecastle's after end at x +11.28 from 3.45 to 5.54 (package 75, B7, measured at her step 4);
    every other file carries one deck, with nothing to close."""
    hull = hull_of(path, builder)
    profile = hull["profile"]
    decks = profile["decks_m"]
    got = run_js(
        tmp_path,
        {"hull": hull},
        """
        const H = d.hull.stations ? null : P.profileHull(d.hull.profile);
        const top = H ? (x => H.station(x).pts[H.station(x).pts.length - 1][0])
          : P.formHull(d.hull).topAt;
        return P.hullFigures(d.hull).filter(f => f.part === 'bulkhead' && f.deck)
          .map(f => ({deck: f.deck, pts: f.pts, top: top(f.pts[0][0])}));
        """,
    )
    ends = {
        "sixty-four": {("roundhouse", "fore"), ("quarterdeck", "fore"), ("forecastle", "aft")},
        "razee-44": {("roundhouse", "fore"), ("quarterdeck", "fore"), ("forecastle", "aft")},
        "frigate-36": {("quarterdeck", "fore"), ("forecastle", "aft")},
        "bilander": {("quarterdeck", "fore")},
        "seventy-four": {("roundhouse", "fore"), ("quarterdeck", "fore"), ("forecastle", "aft")},
        # package 90, the Concepción's, as the 74's (measured at her landing; old: no row)
        "three-decker": {("roundhouse", "fore"), ("quarterdeck", "fore"), ("forecastle", "aft")},
    }.get(Path(path).stem, set())
    at = {(f["deck"], "aft" if f["pts"][0][0] == decks[f["deck"]][0][0] else "fore") for f in got}
    assert at == ends and len(got) == len(ends)
    for f in got:
        pts, word = f["pts"], f["deck"]
        x = pts[0][0]
        assert all(p[0] == x for p in pts)
        assert x in (decks[word][0][0], decks[word][-1][0])
        under = [
            interp(line, x)
            for line in decks.values()
            if line[0][0] < x < line[-1][0] and interp(line, x) < interp(decks[word], x)
        ]
        below = max(under)
        zs = [p[2] for p in pts]
        assert min(zs) == pytest.approx(below, abs=1e-6)
        assert max(zs) == pytest.approx(f["top"], abs=1e-6)
        assert f["top"] > interp(decks[word], x)
        half = len(pts) // 2
        for p, q in zip(pts[:half], reversed(pts[half:]), strict=True):
            assert p[1] > 0.0 and q[1] == pytest.approx(-p[1]) and q[2] == p[2]


# ---------------------------------------------------------------------------
# Package 75 (B5.2, docs/design/Design-ShipsEngineExtensions.md §6.1): the mizen course cut at the
# mast and its yard, on the fixture (tests/rig_fixtures.py) and on the 64's own file; the razee
# keeps a spanker on a gaff
# ---------------------------------------------------------------------------

MIZEN_COURSE = "mizzen.course"
FIXTURE = "the fixture"  # a case's rig: the fixture of its section, or a file's own
MIZEN_RIGS = [FIXTURE, SIXTY_FOUR]


def taffrail_of(graph: dict) -> list:
    """Where a sheet led to the stern is drawn to, on the centreline (`client/projection.js`'s
    `taffrail`): the stern's line's top on a hull drawn from her profile (the rail's after end but
    on the cutter, whose rail ends 0.28 m forward of it: old, the rail's end there), else the stern
    of the hull drawn without one."""
    hull = graph["hull"]
    if hull.get("profile"):
        stern = hull["profile"].get("stern_m")
        x, z = stern[-1] if stern else hull["profile"]["rail_m"][0]
        return [x, 0.0, z]
    return [-0.52 * hull["length_waterline_m"], 0.0, 1.02 * hull["deck_height_m"]]


def rail_tops(hull: dict) -> list:
    """The top of her drawn side, [x, z, half-breadth] aft to forward, read from the stations the
    server serves: the stern's closure's top, the top of each station with any height, and the
    stem's closure's, the outline stroked straight between them."""
    stations = hull["stations"]
    inner = [st for st in stations[1:-1] if st[-1][1] - st[0][1] > 1e-6]
    return [st[-1] for st in [stations[0], *inner, stations[-1]]]


def rail_end(hull: dict, x: float, sign: float) -> list:
    """Where a line that comes down abreast `x` on side `sign` ends (`client/projection.js`'s
    `sideEnd`): on her drawn rail there, x held between the taffrail and the stem head."""
    tops = rail_tops(hull)
    held = min(max(x, tops[0][0]), tops[-1][0])
    half = interp([(t[0], t[2]) for t in tops], held)
    return [held, sign * half, interp([(t[0], t[1]) for t in tops], held)]


def mizen_by_the_wind(
    tack: str,
    sheet_deg: float = 30.0,
    state: SailState = SailState.SET,
    reefs: int = 0,
    rig: str = FIXTURE,
) -> dict:
    """`frigate_with_mizen_yard()`, or the file `rig`, under plain sail on `tack`, her mizen
    course in `state`, sheeted `sheet_deg` off the centreline: the graph and snapshot."""
    ship = frigate_with_mizen_yard() if rig == FIXTURE else make_ship(rig)
    for sid in ship.groups["plain sail"]:
        ship.sails[sid].state = SailState.SET
    course = ship.sails[MIZEN_COURSE]
    set_sheet_angle(ship, course, math.radians(sheet_deg))
    course.state, course.reefs = state, reefs
    awa = math.radians(60.0) * (1.0 if tack == "starboard" else -1.0)
    return ship_state(ship, awa=awa, tack=tack)


MIZEN_FIGURES = """
    const sk = P.buildSkeleton(d.graph, d.snap);
    const y = sk.spars['mizzen.yard'], m = sk.spars['mizzen.mast'];
    const course = sk.figures.filter(f => f.id === 'mizzen.course');
    const fig = course.length ? course[0] : null;
    const pts = fig ? fig.path.reduce((a, seg) => a.concat(seg), []) : [];
    const off = p => [Math.hypot(p[0] - m.xAt(p[2]), p[1]), p[2]];
    return {
      heel: y.a, peak: y.b, truss: y.truss, mx: m.xAt(y.truss[2]),
      corners: fig ? fig.corners : null, off: fig ? fig.corners.map(off) : null,
      path: pts, pathOff: pts.map(off), state: fig ? fig.state : null,
      lines: sk.figures.filter(f => f.kind === 'line' && (f.of === 'mizzen.yard' ||
        f.of === 'mizzen.course')).map(f => ({id: f.id, cls: f.cls, pts: f.pts,
        off: f.pts.map(off)})),
      masthead: m.head,
    };
"""


def _course_and_yard(graph: dict) -> tuple[dict, dict, float]:
    sail = next(s for s in graph["sails"] if s["id"] == MIZEN_COURSE)
    yard = next(s for s in graph["spars"] if s["id"] == "mizzen.yard")
    return sail, yard, graph["hull"]["deck_height_m"]


def _mast_line(graph: dict) -> tuple[list, list]:
    """The mizzen mast's raked line (`client/projection.js`'s `xAt`): a point on it at the deck
    and its direction up the mast."""
    mast = next(s for s in graph["spars"] if s["id"] == "mizzen.mast")
    deck = graph["hull"]["deck_height_m"]
    slope = -math.tan(mast.get("rake") or 0.0)
    up = math.hypot(slope, 1.0)
    return [mast["x_m"], 0.0, deck], [slope / up, 0.0, 1.0 / up]


def _off_the_line(p: list, origin: list, axis: list) -> list:
    """The part of p's offset from a line square to it (the line through `origin` along the
    unit `axis`)."""
    d = [a - b for a, b in zip(p, origin, strict=True)]
    along = sum(a * b for a, b in zip(d, axis, strict=True))
    return [a - along * b for a, b in zip(d, axis, strict=True)]


@needs_node
@pytest.mark.parametrize("rig", MIZEN_RIGS)
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_the_mizen_yard_is_slung_at_its_truss_its_fore_part_to_windward(tmp_path, tack, rig):
    """Ext §6.1: the truss at the mast at deck plus the throat's height; the course swung whole
    about the mast, where its luff is laced, by the sheet's angle to the sheet's side, on its
    corners (each as far from the mast and from the others as the file has it); the yard's
    after part along its head to the peak, and the bare fore part on the same line forward of
    the mast by the rest of the yard, to windward as the after part lies to leeward. Its one
    sheet runs from the clew to the taffrail on the centreline."""
    data = mizen_by_the_wind(tack, rig=rig)
    got = run_js(tmp_path, data, MIZEN_FIGURES)
    sail, yard, deck = _course_and_yard(data["graph"])
    origin, axis = _mast_line(data["graph"])
    lee = 1.0 if tack == "larboard" else -1.0  # +1 starboard
    file = [[q[0], 0.0, deck + q[1]] for q in sail["corners_m"]]  # tack, throat, peak, clew
    heel, peak, truss = got["heel"], got["peak"], got["truss"]
    truss_z = deck + sail["corners_m"][1][1]
    on_mast = origin[0] + axis[0] / axis[2] * (truss_z - deck)
    assert truss == [pytest.approx(on_mast), 0.0, pytest.approx(truss_z)]
    assert heel[0] > truss[0] > peak[0]  # the fore part forward of the mast, the head abaft it
    assert heel[1] * lee < 0.0 < peak[1] * lee  # the fore part to windward, the peak to leeward
    assert math.dist(heel, peak) == pytest.approx(yard["length_m"])
    u = [p - t for p, t in zip(peak, truss, strict=True)]
    w = [h - t for h, t in zip(heel, truss, strict=True)]
    normal = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
    assert math.hypot(*normal) / math.hypot(*u) < 1e-6  # heel, truss and peak on one line
    # the corners, drawn [throat, peak, clew, tack]: swung whole, each as far from the mast and
    # from the others as in the file; the luff on the mast within 0.1 m; the throat at the truss
    # and the peak at the yard's peak
    drawn = [got["corners"][i] for i in (3, 0, 1, 2)]  # tack, throat, peak, clew
    for i, (p, q) in enumerate(zip(drawn, file, strict=True)):
        off_p, off_q = _off_the_line(p, origin, axis), _off_the_line(q, origin, axis)
        assert math.hypot(*off_p) == pytest.approx(math.hypot(*off_q), abs=1e-6), i
        for j in range(i):
            assert math.dist(p, drawn[j]) == pytest.approx(math.dist(q, file[j]), abs=1e-6)
    assert math.hypot(*_off_the_line(drawn[0], origin, axis)) <= 0.1  # the tack on the mast
    assert math.dist(drawn[1], truss) <= 0.1 and drawn[2] == pytest.approx(peak)
    # the sheet's angle about the mast: the peak's offset from it, swung from the file's
    off_p, off_q = _off_the_line(peak, origin, axis), _off_the_line(file[2], origin, axis)
    cos = sum(a * b for a, b in zip(off_p, off_q, strict=True)) / (
        math.hypot(*off_p) * math.hypot(*off_q)
    )
    assert math.degrees(math.acos(min(cos, 1.0))) == pytest.approx(30.0, abs=1e-6)
    assert drawn[3][1] * lee > 0.5  # the clew to leeward
    sheets = [ln for ln in got["lines"] if ln["cls"] == "sheet"]
    assert [s["id"] for s in sheets] == ["mizzen.course.sheet"]
    assert sheets[0]["pts"] == [
        pytest.approx(drawn[3]),
        pytest.approx(taffrail_of(data["graph"]), abs=1e-9),
    ]


@needs_node
@pytest.mark.parametrize("rig", MIZEN_RIGS)
def test_the_course_unswung_lies_on_its_files_corners(tmp_path, rig):
    """With its sheet at no angle the course lies in the fore-and-aft plane on the file's
    corners, to the millimetre: the drawing is the file's cut, swung."""
    data = mizen_by_the_wind("larboard", rig=rig)
    for s in data["snap"]["sails"]:
        if s["id"] == MIZEN_COURSE:
            s["sheet_angle"] = 0.0
    got = run_js(tmp_path, data, MIZEN_FIGURES)
    sail, _yard, deck = _course_and_yard(data["graph"])
    drawn = [got["corners"][i] for i in (3, 0, 1, 2)]  # tack, throat, peak, clew
    for p, q in zip(drawn, sail["corners_m"], strict=True):
        assert p == pytest.approx([q[0], 0.0, deck + q[1]], abs=1e-3)


@needs_node
@pytest.mark.parametrize("rig", MIZEN_RIGS)
def test_the_mizen_yards_lifts_hold_its_after_part_from_the_masthead(tmp_path, rig):
    """The lifts of every yard drawn faint (B5.1): the mizen yard's from its after part, where
    the sail hangs, the pair about its middle a twentieth of it apart either way (the starboard
    one nearer the peak), so that neither is drawn over the other, and the derrick nearer the
    peak, each up to the mizzen mast's head; no brace."""
    got = run_js(tmp_path, mizen_by_the_wind("larboard", rig=rig), MIZEN_FIGURES)
    truss, peak = got["truss"], got["peak"]
    lifts = {ln["id"]: ln["pts"] for ln in got["lines"] if ln["cls"] == "lift"}
    shares = {
        "mizzen.yard.derrick": 2.0 / 3.0,
        "mizzen.yard.lift.starboard": 0.55,
        "mizzen.yard.lift.larboard": 0.45,
    }
    assert set(lifts) == set(shares)
    for lid, (foot, top) in lifts.items():
        want = [t + shares[lid] * (p - t) for t, p in zip(truss, peak, strict=True)]
        assert foot == pytest.approx(want), lid
        assert top == pytest.approx(got["masthead"]), lid
    starboard, larboard = (
        lifts["mizzen.yard.lift.starboard"][0],
        lifts["mizzen.yard.lift.larboard"][0],
    )
    assert math.dist(starboard, larboard) == pytest.approx(0.1 * math.dist(truss, peak))
    assert not [ln for ln in got["lines"] if ln["cls"] == "brace"]


HEELS = [0.0, 0.15, -0.15, 0.3, -0.3]


@needs_node
@pytest.mark.parametrize("rig", MIZEN_RIGS)
@pytest.mark.parametrize("facing_deg", [0.0, 45.0, 90.0, 135.0, 225.0])
def test_the_frame_holds_the_mizen_yards_swing_across_states(tmp_path, facing_deg, rig):
    """Ext §6.1: `fullRigFrame` reaches the yard's swing about its truss, the fore part's with
    it, at the heights of the yard's ends and the sail's foot and at the quarters as well as
    the four sides, so every point of the yard, the course and their lines lies within the
    frame alone, upright or heeled; and the view's scale is the same on either tack, at any
    sheet, set, in the gear or furled."""
    states = {
        f"{tack}-{sheet}-{state.value}": mizen_by_the_wind(tack, sheet, state, rig=rig)
        for tack in ("starboard", "larboard")
        for sheet in (18.0, 45.0, 85.0)
        for state in (SailState.SET, SailState.IN_THE_GEAR, SailState.FURLED)
    }
    body = f"""
        const f = {math.radians(facing_deg)};
        const mizen = g => [g.id, g.of].some(i => i === 'mizzen.yard' || i === 'mizzen.course');
        const out = {{}};
        Object.keys(d).forEach(k => {{
          const sk = P.buildSkeleton(d[k].graph, d[k].snap);
          out[k] = {json.dumps(HEELS)}.map(h => {{
            const proj = P.makeProjector(f, h);
            const fr = sk.frame.map(proj);
            const xs = fr.map(p => p.x), ys = fr.map(p => p.y);
            const box = {{minX: Math.min(...xs), maxX: Math.max(...xs),
                          minY: Math.min(...ys), maxY: Math.max(...ys)}};
            let over = -1e9, n = 0;
            sk.figures.filter(mizen).forEach(g => {{
              (g.path ? P.flattenPath(g.path) : g.pts).map(proj).forEach(q => {{
                over = Math.max(over, box.minX - q.x, q.x - box.maxX, box.minY - q.y,
                                q.y - box.maxY);
                n += 1;
              }});
            }});
            return {{frame: box, over: over, n: n, bounds: P.project(sk, f, h).bounds}};
          }});
        }});
        return out;
    """
    got = run_js(tmp_path, states, body)
    first = got[next(iter(got))]
    for name, views in got.items():
        for heel, view, same in zip(HEELS, views, first, strict=True):
            assert view["n"] > 10 and view["over"] <= 1e-6, (name, heel, view["over"])
            for k in ("minX", "maxX", "minY", "maxY"):
                assert view["frame"][k] == pytest.approx(same["frame"][k], abs=1e-6), (name, k)
                assert view["bounds"][k] == pytest.approx(same["bounds"][k], abs=1e-6), (name, k)


def _off_the_segment(p: list, a: list, b: list) -> float:
    """How far the point p lies from the segment a-b."""
    u = [y - x for x, y in zip(a, b, strict=True)]
    t = sum((q - x) * c for q, x, c in zip(p, a, u, strict=True)) / sum(c * c for c in u)
    t = max(0.0, min(1.0, t))
    return math.dist(p, [x + t * c for x, c in zip(a, u, strict=True)])


@needs_node
@pytest.mark.parametrize("rig", MIZEN_RIGS)
def test_the_course_is_brailed_to_the_mast_and_furled_along_its_yard(tmp_path, rig):
    """Ext §6.1: in the gear the course is gathered to the mast and up under the yard, its foot
    hauled up the mast and its leech in along the yard by the gear's depth (IN_GEAR_DEPTH,
    0.35), its sheet from the clew brailed in with it; furled, a bundle along the yard's after
    part, aloft, with no sheet drawn. The yard stays where it was."""
    lee = run_js(tmp_path, mizen_by_the_wind("larboard", rig=rig), MIZEN_FIGURES)
    gear = mizen_by_the_wind("larboard", state=SailState.IN_THE_GEAR, rig=rig)
    brailed = run_js(tmp_path, gear, MIZEN_FIGURES)
    furled = run_js(
        tmp_path, mizen_by_the_wind("larboard", state=SailState.FURLED, rig=rig), MIZEN_FIGURES
    )
    truss, peak = lee["truss"], lee["peak"]
    for got in (brailed, furled):
        assert got["truss"] == pytest.approx(truss) and got["peak"] == pytest.approx(peak)
    luff = truss[2] - lee["corners"][3][2]
    head_aft = lee["off"][1][0]  # the peak's distance abaft the mast
    assert min(z for _aft, z in lee["pathOff"]) < truss[2] - 0.9 * luff  # set, down to its foot
    assert brailed["state"] == "in_the_gear"
    for aft, z in brailed["pathOff"]:  # to the millimetre, as the driver's below
        assert z >= truss[2] - 0.35 * luff - 1e-3
        assert aft <= 0.35 * head_aft + 0.8 + 1e-3
    # the sheet from the clew in the bundle, not where it stood set, to the taffrail
    (sheet,) = [ln for ln in brailed["lines"] if ln["cls"] == "sheet"]
    aft, z = sheet["off"][0]
    assert truss[2] - 0.35 * luff < z < truss[2] and 0.0 < aft <= 0.35 * head_aft + 0.8
    assert sheet["pts"][1] == pytest.approx(taffrail_of(gear["graph"]), abs=1e-9)
    assert furled["state"] == "furled"
    assert max(_off_the_segment(p, truss, peak) for p in furled["path"]) <= 0.35 + 1e-6
    assert not [ln for ln in furled["lines"] if ln["cls"] == "sheet"]  # furled: none drawn


@needs_node
@pytest.mark.parametrize("path", PROFILED)
def test_the_courses_sheet_leads_to_the_taffrail_of_a_hull_drawn_from_its_profile(tmp_path, path):
    """Ext §6.1: where the file gives a profile, as every file does, the course's sheet runs from
    its clew to the profile's taffrail (`taffrail_of`) on the centreline, not to the stern of the
    hull drawn without one. The fixture's rig on each profiled hull served; the 64's own course on
    her own file in the cases above and in `test_her_after_sails_sheets_lead_to_her_own_taffrail`.
    Old beside new, the cutter's: the rail's after end, x -9.23 at 1.83 m, to the stern's line's
    top, x -9.51 at 1.95 m, 0.28 m abaft it, where her transom's top is drawn."""
    data = mizen_by_the_wind("larboard")
    data["graph"]["hull"] = ship_state(make_ship(path))["graph"]["hull"]
    got = run_js(tmp_path, data, MIZEN_FIGURES)
    taffrail = taffrail_of(data["graph"])
    length = data["graph"]["hull"]["length_waterline_m"]
    (sheet,) = [ln["pts"] for ln in got["lines"] if ln["cls"] == "sheet"]
    assert sheet[0] == pytest.approx(got["corners"][2])  # the clew
    assert sheet[1] == pytest.approx(taffrail, abs=1e-3)
    # not the stern drawn without a profile: the same sheet on her hull with none, drawn, ends more
    # than 0.1 m from it (old: its x alone, 0.52 of her length abaft the middle, which the polacres'
    # taffrails meet within 0.018 and 0.044 m; package 90, the lead's nudge 182)
    bare = without_profile(copy.deepcopy(data))
    (bare_sheet,) = [
        ln["pts"] for ln in run_js(tmp_path, bare, MIZEN_FIGURES)["lines"] if ln["cls"] == "sheet"
    ]
    assert bare_sheet[1] == pytest.approx([-0.52 * length, 0.0, bare_sheet[1][2]], abs=1e-3)
    assert math.dist(sheet[1], bare_sheet[1]) > 0.1


@needs_node
@pytest.mark.parametrize("rig", MIZEN_RIGS)
def test_a_reef_raises_the_courses_foot_up_the_mast(tmp_path, rig):
    """Ext §6.1: the reef raises the foot as a gaff sail's does: the tack up the luff on the mast
    by the reef's share of it (the curve class's `reef_factor`, served), the clew with it."""
    whole = run_js(tmp_path, mizen_by_the_wind("larboard", rig=rig), MIZEN_FIGURES)
    data = mizen_by_the_wind("larboard", reefs=1, rig=rig)
    reefed = run_js(tmp_path, data, MIZEN_FIGURES)
    sail, _yard, _deck = _course_and_yard(data["graph"])
    rise = sail["reef_factor"] * (whole["corners"][0][2] - whole["corners"][3][2])
    assert rise > 0.5
    assert reefed["corners"][3][2] == pytest.approx(whole["corners"][3][2] + rise)
    assert reefed["off"][3][0] <= 0.1  # the tack still on the mast
    assert reefed["corners"][2][2] == pytest.approx(whole["corners"][2][2] + rise)
    assert reefed["corners"][:2] == [pytest.approx(p) for p in whole["corners"][:2]]


@needs_node
def test_a_whole_lateen_with_its_cut_is_drawn_as_a_standing_lug_to_leeward(tmp_path):
    """Ext §6.1: a lateen with four corners and no key, neither cut at the mast nor `dipping` (no
    file's), is drawn by the lug's cut as a standing sail on the lee side of its tack, its yard from
    the cut's throat to its peak, not at the fixed tilt a lateen yard with no cut keeps; on the good
    hand, as every lug's, swung about its mast's raked line through its slings (package 90, V-l):
    the fixture's mizzen, raked 4.5 degrees. A whole lateen, with `dipping`, is drawn as its own
    since package 90 (V1, the cases at the end). As at 5aac478 the yard's ends stood at the cut's
    heights, swung about the slings' upright: the throat 0.027 m higher than now and the peak 0.054
    m lower."""
    doc = frigate_with_mizen_yard_doc()
    next(s for s in doc["sails"] if s["id"] == MIZEN_COURSE).pop("cut_at_mast")
    ship = ship_from_dict(doc, "whole.yaml")
    course = ship.sails[MIZEN_COURSE]
    course.state = SailState.SET
    set_sheet_angle(ship, course, math.radians(30.0))
    data = ship_state(ship, awa=math.radians(-60.0), tack="larboard")
    got = run_js(
        tmp_path,
        data,
        """
        const sk = P.buildSkeleton(d.graph, d.snap);
        const y = sk.spars['mizzen.yard'], m = sk.spars['mizzen.mast'];
        const pieces = sk.figures.filter(f => f.id === 'mizzen.course');
        return {a: y.a, b: y.b, sling: y.centre, run: m.xAt(y.centre[2] + 1) - m.xAt(y.centre[2]),
                cut: !!y.cutAtMast, n: pieces.length, corners: pieces[0].corners};
        """,
    )
    deck = data["graph"]["hull"]["deck_height_m"]
    sail = next(s for s in data["graph"]["sails"] if s["id"] == MIZEN_COURSE)
    a = next(s for s in data["snap"]["sails"] if s["id"] == MIZEN_COURSE)["sheet_angle"]
    _tack, throat, peak, _clew = sail["corners_m"]
    sx = throat[0] + (peak[0] - throat[0]) / 3.0
    assert not got["cut"] and got["n"] >= 1
    assert got["run"] < -0.05  # raked aft
    # to starboard, the lee of the larboard tack
    for end, q in (("a", throat), ("b", peak)):
        want = _about_the_mast(q, sx, deck, got["sling"], got["run"], -a)
        assert got[end] == pytest.approx(want, abs=1e-6)
    assert got["b"][1] > 0.5 and got["corners"][2][1] > 0.5  # the peak and the clew to leeward


@needs_node
@pytest.mark.parametrize("rig", MIZEN_RIGS)
def test_the_course_as_the_game_serves_it_is_drawn_at_its_mast(tmp_path, rig):
    """The rig's world through the game's own doors (`/api/ship`, `/api/state`): the graph
    serves the course's cut and key and the yard's class, and the drawing takes them as above.
    As she starts, the course furled at no sheet: the yard in the fore-and-aft plane, slung at
    its truss, the course a bundle along its after part; then set and sheeted, to leeward of
    the tack the state gives, the yard's fore part to windward, its sheet to the taffrail."""
    pytest.importorskip("fastapi")
    from own_page import PageClient

    from freesail.ui.server import Driver, create_app

    path = write_ship(frigate_with_mizen_yard_doc(), tmp_path) if rig == FIXTURE else rig
    scenario = Scenario(wind_from_deg=0.0, wind_speed_kn=10.0, ship_heading_deg=60.0)
    world = make_world(7, str(path), scenario)
    world.tick()  # her tack and her sails' states are read at a tick
    course = world.ship.sails[MIZEN_COURSE]
    with PageClient(create_app(Driver(world))) as client:
        start = {"graph": client.get("/api/ship").json(), "snap": client.get("/api/state").json()}
        course.state = SailState.SET
        set_sheet_angle(world.ship, course, math.radians(30.0))
        world.tick()
        sheeted = {"graph": client.get("/api/ship").json(), "snap": client.get("/api/state").json()}
    sail, yard, deck = _course_and_yard(start["graph"])
    assert sail["cut_at_mast"] is True and len(sail["corners_m"]) == 4
    assert yard["class"] == "lateen_yard"
    assert start["snap"]["ship"]["tack"] == sheeted["snap"]["ship"]["tack"] == "larboard"
    origin, axis = _mast_line(start["graph"])
    truss_z = deck + sail["corners_m"][1][1]
    on_mast = origin[0] + axis[0] / axis[2] * (truss_z - deck)

    furled = run_js(tmp_path, start, MIZEN_FIGURES)
    assert furled["state"] == "furled"
    assert furled["truss"] == [pytest.approx(on_mast), 0.0, pytest.approx(truss_z)]
    assert furled["heel"][1] == pytest.approx(0.0) and furled["peak"][1] == pytest.approx(0.0)
    assert furled["heel"][0] > furled["truss"][0] > furled["peak"][0]
    truss, peak = furled["truss"], furled["peak"]
    assert max(_off_the_segment(p, truss, peak) for p in furled["path"]) <= 0.35 + 1e-6
    assert not [ln for ln in furled["lines"] if ln["cls"] == "sheet"]

    set_ = run_js(tmp_path, sheeted, MIZEN_FIGURES)
    assert set_["state"] == "set" and set_["truss"] == pytest.approx(truss)
    assert set_["heel"][1] < 0.0 < set_["peak"][1]  # on the larboard tack: the peak to starboard
    assert set_["corners"][2][1] > 0.5  # the clew to leeward
    (sheet,) = [ln["pts"] for ln in set_["lines"] if ln["cls"] == "sheet"]
    assert sheet == [
        pytest.approx(set_["corners"][2]),
        pytest.approx(taffrail_of(start["graph"]), abs=1e-9),
    ]


# ---------------------------------------------------------------------------
# Package 75 (B5.3, docs/design/Design-ShipsEngineExtensions.md §6.2): the yards under the
# bowsprit, on the fixture (tests/rig_fixtures.py, with the frigate's profile taken away, as it was
# cut), on the pilot's two files as they are (the razee crosses
# no sprit-topsail yard: Indf §17 item 5) and on the profiled files with the fixture's yards cut in
# place of hers on their own bowsprit and jib-boom; the bowsprit stood from the profile's stem head
# (the lead's ruling of 2026-10-29)
# ---------------------------------------------------------------------------

SPRIT_YARDS = ("spritsail.yard", "sprit_topsail.yard")
SPRIT_SAILS = ("spritsail", "sprit_topsail")
SPRIT_RIGS = [FIXTURE, SIXTY_FOUR, RAZEE]
# each yard's spar, and how far the fixture hangs it under that spar's line
SPRIT_HANG = {
    "spritsail.yard": ("bowsprit", SPRITSAIL_HANG_M),
    "sprit_topsail.yard": ("jib_boom", SPRIT_TOPSAIL_HANG_M),
}
CLEW_SPREAD = 0.9  # client/projection.js: a topsail's clews at nine-tenths of the yard below
FOOT_SAG = 0.06  # client/projection.js: the sag of a square sail's foot, a fraction of its depth
HEAD_SPREAD = 0.9  # and a sail with no yard below as broad as nine-tenths of its own
SPRITSAIL_CENTRE_ON_HER_FILES = 0.25  # metres: filed by Steel's cut, hung by the drawing's rule


def sprit_sails(
    state: SailState = SailState.SET,
    reefs: int = 0,
    brace_deg: float = 0.0,
    tack: str = "larboard",
    rig: str = FIXTURE,
) -> dict:
    """`frigate_with_mizen_yard()`, or the file `rig`, under plain sail on `tack` with the wind on
    the quarter, her spritsail and sprit topsail in `state` (the spritsail with `reefs`), the
    yards under the bowsprit braced `brace_deg` from square (positive, the starboard yardarm
    forward): the graph and snapshot."""
    ship = frigate_with_mizen_yard() if rig == FIXTURE else make_ship(rig)
    for sid in ship.groups["plain sail"]:
        ship.sails[sid].state = SailState.SET
    for sid in SPRIT_SAILS:
        if sid in ship.sails:
            sail = ship.sails[sid]
            sail.state, sail.reefs = state, min(reefs, sail.reef_bands)
    for yid in SPRIT_YARDS:
        if yid in ship.spars:
            ship.spars[yid].brace_angle = math.radians(brace_deg)
    awa = math.radians(120.0) * (1.0 if tack == "starboard" else -1.0)
    data = ship_state(ship, awa=awa, tack=tack)
    if rig == FIXTURE:
        # hung by the frigate's spars as a hull with no profile draws them (`head_chain`), and so
        # drawn; a yard cut on a hull drawn from her profile: `with_sprit_yards`
        without_profile(data)
        _fixture_sprit_topsail_along_the_slant(data["graph"])
    return data


def _fixture_sprit_topsail_along_the_slant(graph: dict) -> None:
    """The fixture files its sprit topsail by the heights between its yards (35 m2), and the
    engine's tests read that figure (`tests/test_bowsprit_yards.py`'s polar, its furled windage).
    The drawing reckons a sail between two yards under the bowsprit along the slant between them
    (Ext §6.2, risk 9), so in the graph this section draws, and nowhere else, it is cut so: the
    same trapezoid, nine-tenths of each yard, as deep as that slant (108 m2, about the 64's own).
    Its centre, the trapezoid's along the slant, does not move."""
    spars = {s["id"]: s for s in graph["spars"]}
    below, yard = spars["spritsail.yard"], spars["sprit_topsail.yard"]
    slant = math.hypot(yard["x_m"] - below["x_m"], yard["height_m"] - below["height_m"])
    sail = next(s for s in graph["sails"] if s["id"] == "sprit_topsail")
    sail["area_m2"] = 0.5 * SPREAD * (yard["length_m"] + below["length_m"]) * slant


def sprit_parts(graph: dict) -> tuple[list[str], list[str]]:
    """The yards under the bowsprit and the sails on them a graph carries."""
    spars = {s["id"] for s in graph["spars"]}
    sails = {s["id"] for s in graph["sails"]}
    return [y for y in SPRIT_YARDS if y in spars], [s for s in SPRIT_SAILS if s in sails]


SPRIT_FIGURES = """
    const sk = P.buildSkeleton(d.graph, d.snap || null);
    const mine = ['spritsail.yard', 'sprit_topsail.yard', 'spritsail', 'sprit_topsail'];
    const spar = id => {
      const r = sk.spars[id];
      return r ? {a: r.a, b: r.b, centre: r.centre || null, half: r.half || null} : null;
    };
    const sails = {};
    sk.figures.filter(f => f.kind === 'sail' && mine.includes(f.id)).forEach(f => {
      sails[f.id] = {state: f.state, corners: f.corners, path: P.flattenPath(f.path)};
    });
    const fore = sk.spars['fore.mast'];
    const topZ = fore.head[2] - 1;
    return {
      spars: {bowsprit: spar('bowsprit'), jib_boom: spar('jib_boom'),
              'spritsail.yard': spar('spritsail.yard'),
              'sprit_topsail.yard': spar('sprit_topsail.yard')},
      drawn: sk.figures.filter(f => f.kind === 'spar' && mine.includes(f.id))
        .map(f => ({id: f.id, pts: f.pts, hoist: f.hoist})),
      sails: sails,
      lines: sk.figures.filter(f => f.kind === 'line' && mine.includes(f.of))
        .map(f => ({id: f.id, cls: f.cls, pts: f.pts})),
      foreTop: [fore.xAt(topZ), topZ],
      foreX: fore.x,
    };
"""


def head_chain(graph: dict) -> dict[str, tuple[list, list]]:
    """The bowsprit and the booms on it, heel and end, as the drawing stands them: with a
    profile, the bowsprit from the stem head (the rail there if that is lower), as long as the
    file has it, up to its end's height above the datum (B5.3; the lead's ruling of
    2026-10-29); without one, from its `x_m` on the datum, rising its `height_m` (at most 0.95
    of its length), as before; a boom from the end of the spar it is on, up to its own end's
    height (at most 0.7 of its length)."""
    hull = graph["hull"]
    deck, profile = hull["deck_height_m"], hull.get("profile")
    spars = {s["id"]: s for s in graph["spars"]}
    out: dict[str, tuple[list, list]] = {}

    def place(sid: str) -> tuple[list, list]:
        if sid not in out:
            s = spars[sid]
            length, height = s["length_m"], s["height_m"]
            if s["class"] == "bowsprit" and profile:
                hx, hz = profile["stem_m"][-1]
                heel = [hx, 0.0, min(hz, interp(profile["rail_m"], hx))]
                rise = min(max(deck + height - heel[2], 0.0), 0.95 * length)
            elif s["class"] == "bowsprit":
                heel, rise = [s["x_m"], 0.0, deck], min(height, 0.95 * length)
            else:
                heel = place(s["parent"])[1]
                rise = max(min(deck + height - heel[2], 0.7 * length), 0.0)
            reach = math.sqrt(max(length * length - rise * rise, 0.0))
            out[sid] = (heel, [heel[0] + reach, 0.0, heel[2] + rise])
        return out[sid]

    for s in graph["spars"]:
        if s["class"] in ("bowsprit", "jib_boom", "flying_jib_boom"):
            place(s["id"])
    return out


def _on_the_line(heel: list, end: list, x: float) -> float:
    """The height of the line heel-end at x."""
    return heel[2] + (end[2] - heel[2]) * (x - heel[0]) / (end[0] - heel[0])


def with_sprit_yards(path: str) -> dict:
    """The file's served graph with the fixture's two yards under the bowsprit, their square
    sails and their lines (tests/rig_fixtures.py), in place of any of her own, cut on her own
    bowsprit and jib-boom as they are drawn from her stem head (`head_chain`) as the fixture cuts
    them on the frigate's: at its stations and hangs, as long as her fore topsail and fore
    topgallant yards, the spritsail down to a metre above the water and the sprit topsail the
    trapezoid to the spritsail yard's arms; both set (the graph's state: no snapshot)."""
    graph = graph_of(path)
    own = {*SPRIT_YARDS, *SPRIT_SAILS}
    graph["spars"] = [s for s in graph["spars"] if s["id"] not in own]
    graph["sails"] = [s for s in graph["sails"] if s["id"] not in own]
    graph["lines"] = [ln for ln in graph["lines"] if ln["of"] not in own]
    fixture = queries.ship_graph(frigate_with_mizen_yard())
    deck = graph["hull"]["deck_height_m"]
    chain = head_chain(graph)
    length = {s["id"]: s["length_m"] for s in graph["spars"]}

    def station(on: str, share: float, hang: float) -> tuple[float, float]:
        heel, end = chain[on]
        return heel[0] + share * (end[0] - heel[0]), heel[2] + share * (end[2] - heel[2]) - hang

    ss_x, ss_z = station("bowsprit", SPRITSAIL_STATION, SPRITSAIL_HANG_M)
    st_x, st_z = station("jib_boom", SPRIT_TOPSAIL_STATION, SPRIT_TOPSAIL_HANG_M)
    ss_len, st_len = length["fore.topsail.yard"], length["fore.topgallant.yard"]
    ss_depth = ss_z - SPRITSAIL_FOOT_ABOVE_WATER_M
    head, foot, gap = SPREAD * st_len, SPREAD * ss_len, st_z - ss_z
    up = (2.0 * head + foot) / (3.0 * (head + foot))
    spars = {
        "spritsail.yard": {"x_m": ss_x, "height_m": ss_z - deck, "length_m": ss_len},
        "sprit_topsail.yard": {"x_m": st_x, "height_m": st_z - deck, "length_m": st_len},
    }
    sails = {
        "spritsail": {
            "area_m2": SPREAD * ss_len * ss_depth,
            "x_m": ss_x,
            "centre_height_m": ss_z - 0.5 * ss_depth,
        },
        "sprit_topsail": {
            "area_m2": 0.5 * (head + foot) * math.hypot(st_x - ss_x, gap),
            "x_m": ss_x + up * (st_x - ss_x),
            "centre_height_m": ss_z + up * gap,
        },
    }
    graph["spars"] += [{**s, **spars[s["id"]]} for s in fixture["spars"] if s["id"] in spars]
    graph["sails"] += [
        {**s, **sails[s["id"]], "state": "set"} for s in fixture["sails"] if s["id"] in sails
    ]
    graph["lines"] += [ln for ln in fixture["lines"] if ln["of"] in spars or ln["of"] in sails]
    return graph


@needs_node
@pytest.mark.parametrize("rig", SPRIT_RIGS)
@pytest.mark.parametrize("state", [SailState.SET, SailState.IN_THE_GEAR, SailState.FURLED])
def test_each_yard_under_the_bowsprit_stands_at_its_station_under_its_spar(tmp_path, state, rig):
    """Ext §6.2: a yard on the bowsprit or the jib-boom stands at its own `x_m` at deck plus its
    `height_m`, with no slinging offset and no hoist whatever its sail's state, its arms across
    the ship, as far under its spar's drawn line as the fixture hangs it (within its file's
    tenth of a metre); not at its spar's heel, where the trial's spritsail hung with its foot
    two metres under the water (Eng §5). On her files, each under the spar as it is drawn from
    her stem head: the razee's heel, lowered to her rail, leaves her spritsail yard 0.04 m lower
    under it than the 64's."""
    data = sprit_sails(state, rig=rig)
    got = run_js(tmp_path, data, SPRIT_FIGURES)
    deck = data["graph"]["hull"]["deck_height_m"]
    spars = {s["id"]: s for s in data["graph"]["spars"]}
    yards, _sails = sprit_parts(data["graph"])
    for yid in yards:
        on, hang = SPRIT_HANG[yid]
        yard, drawn = spars[yid], got["spars"][yid]
        at = [yard["x_m"], 0.0, deck + yard["height_m"]]
        half = yard["length_m"] / 2.0
        assert yard["parent"] == on
        assert drawn["centre"] == pytest.approx(at, abs=1e-9)
        assert drawn["a"] == pytest.approx([at[0], -half, at[2]], abs=1e-9)
        assert drawn["b"] == pytest.approx([at[0], half, at[2]], abs=1e-9)
        heel, end = got["spars"][on]["a"], got["spars"][on]["b"]
        assert heel[0] + 1.0 < at[0] < end[0]  # under its spar, not at its heel
        assert _on_the_line(heel, end, at[0]) - at[2] == pytest.approx(hang, abs=0.1)
    drawn_yards = [f for f in got["drawn"] if f["id"] in yards]
    assert {f["id"]: f["hoist"] for f in drawn_yards} == dict.fromkeys(yards, 1)


@needs_node
@pytest.mark.parametrize("rig", SPRIT_RIGS)
def test_the_spritsail_hangs_from_its_yard_and_the_sprit_topsail_is_sheeted_to_its_arms(
    tmp_path, rig
):
    """Ext §6.2: the spritsail, with no yard below it, hangs from its yard as `squareCut` hangs
    any such sail, nine-tenths of its yard broad, head and foot, and its area over that deep.
    The sprit topsail's clews are at the spritsail yard's arms, at nine-tenths of it as every
    topsail's are at the yard below (within 0.1 m: Ext §6.5), and its head along its own yard:
    the trapezoid between the two yards. Each is drawn to its file's area along the slant between
    its yards within a twentieth, and its centre where the file puts the sail's force (its `x_m`
    and `centre_height_m`, within 0.1 m: the drawing against the physics). Her spritsail is filed
    by Steel's cloths and depth, 14.9 m broad and 6.9 m deep, and hangs nine-tenths of her yard
    broad, 15.8 m, so a little shallower: its centre drawn 0.16 m high on the 64 and 0.20 m on
    the razee, within SPRITSAIL_CENTRE_ON_HER_FILES."""
    data = sprit_sails(rig=rig)
    got = run_js(tmp_path, data, SPRIT_FIGURES)
    sails = {s["id"]: s for s in data["graph"]["sails"]}
    yard = got["spars"]["spritsail.yard"]
    ss = got["sails"]["spritsail"]["corners"]  # larboard head, starboard head, clews
    x, _y, z = yard["centre"]
    spread = HEAD_SPREAD * 2.0 * yard["half"]
    deep = sails["spritsail"]["area_m2"] / spread
    assert ss == [
        pytest.approx([x, -spread / 2.0, z]),
        pytest.approx([x, spread / 2.0, z]),
        pytest.approx([x, spread / 2.0, z - deep]),
        pytest.approx([x, -spread / 2.0, z - deep]),
    ]
    drawn = [("spritsail", ss)]
    if "sprit_topsail" in got["sails"]:
        top_yard = got["spars"]["sprit_topsail.yard"]
        st = got["sails"]["sprit_topsail"]["corners"]
        arm = CLEW_SPREAD * yard["half"]
        assert math.dist(st[2], [x, arm, z]) <= 0.1 and math.dist(st[3], [x, -arm, z]) <= 0.1
        for corner in st[:2]:  # the head along its own yard
            assert corner[0] == pytest.approx(top_yard["centre"][0])
            assert corner[2] == pytest.approx(top_yard["centre"][2])
        assert span(st[0], st[1]) <= 2.0 * top_yard["half"] + 1e-6
        drawn.append(("sprit_topsail", st))
    else:
        assert rig == RAZEE  # she alone crosses none
    for sid, c in drawn:
        assert slant_area(c) == pytest.approx(sails[sid]["area_m2"], rel=0.05), sid
        head, foot = span(c[0], c[1]), span(c[3], c[2])
        up = (2.0 * head + foot) / (3.0 * (head + foot))  # the trapezoid's centroid, from the foot
        mid_head = [(p + q) / 2.0 for p, q in zip(c[0], c[1], strict=True)]
        mid_foot = [(p + q) / 2.0 for p, q in zip(c[3], c[2], strict=True)]
        centre = [f + up * (h - f) for f, h in zip(mid_foot, mid_head, strict=True)]
        file = [sails[sid]["x_m"], 0.0, sails[sid]["centre_height_m"]]
        within = SPRITSAIL_CENTRE_ON_HER_FILES if sid == "spritsail" and rig != FIXTURE else 0.1
        assert centre == pytest.approx(file, abs=within), sid


@needs_node
def test_her_sprit_topsail_is_drawn_along_the_slant_to_its_files_area(tmp_path):
    """Ext §6.2's risk 9, on her own yards. They hang where Steel's 9 yards of depth put them, 8.23
    m apart along the slant and 3.97 m by their heights, the sail's plane sloping far forward;
    `squareCut` takes the gap along that slant for a yard under the bowsprit alone (old beside
    new): the file's 103 m2 by the heights' gap filled the head to the whole yard, 10.50 m, and
    still reckoned 52 m2 by the heights, or 108 m2 as it lay along the slant; by the slant the
    head is 9.30 m and the foot 15.75 m, against Steel's 9.72 and 15.43, 103 m2. Its centre is
    the file's, its belly and festoons reckoned by the slant."""
    data = sprit_sails(rig=SIXTY_FOUR)
    got = run_js(tmp_path, data, SPRIT_FIGURES)
    spars = {s["id"]: s for s in data["graph"]["spars"]}
    sail = next(s for s in data["graph"]["sails"] if s["id"] == "sprit_topsail")
    below, yard = spars["spritsail.yard"], spars["sprit_topsail.yard"]
    gap = yard["height_m"] - below["height_m"]
    slant = math.hypot(yard["x_m"] - below["x_m"], gap)
    assert gap == pytest.approx(3.97, abs=0.05) and slant == pytest.approx(9.0 * 0.9144, abs=0.05)
    c = got["sails"]["sprit_topsail"]["corners"]
    head, foot = span(c[0], c[1]), span(c[3], c[2])
    assert foot == pytest.approx(CLEW_SPREAD * below["length_m"])
    assert head == pytest.approx(2.0 * sail["area_m2"] / slant - foot)
    assert head == pytest.approx(9.30, abs=0.05)  # within Steel's cloths, and within its yard
    assert head < yard["length_m"]
    assert slant_area(c) == pytest.approx(sail["area_m2"], abs=0.5)
    assert quad_area(c) < 0.55 * sail["area_m2"]  # by the heights it would fall far short
    # the foot's sag is reckoned by the slant, not by the heights: its control point (the path's
    # head, leech, foot, leech) stands twice FOOT_SAG of the slant under the mean of the clews
    control = run_js(
        tmp_path,
        data,
        """
        const sk = P.buildSkeleton(d.graph, d.snap);
        return sk.figures.find(f => f.kind === 'sail' && f.id === 'sprit_topsail').path[3][0];
        """,
    )
    clews = 0.5 * (c[2][2] + c[3][2])
    assert control[2] == pytest.approx(clews - 2.0 * FOOT_SAG * slant, abs=1e-6)


@needs_node
@pytest.mark.parametrize("rig", [FIXTURE, SIXTY_FOUR])
@pytest.mark.parametrize(
    "facing_deg,order",
    [
        (0.0, ("jib_boom", "sprit_topsail", "sprit_topsail.yard")),
        (30.0, ("jib_boom", "sprit_topsail", "sprit_topsail.yard")),
        (45.0, ("jib_boom", "sprit_topsail", "sprit_topsail.yard")),
        (60.0, ("jib_boom", "sprit_topsail", "sprit_topsail.yard")),
        (180.0, ("sprit_topsail", "jib_boom")),
    ],
)
def test_the_jib_boom_is_drawn_behind_the_sprit_topsail_from_ahead(
    tmp_path, facing_deg, order, rig
):
    """The sprit topsail stands forward of the jib-boom all the way up to its yard (on the 64, by
    0.95-1.35 m): seen from ahead the spar is behind the sail, and it does not end in the cloth,
    as it did sorted at its own middle. A jib-boom with a yard under it is sorted at its heel. From
    astern the spar is drawn over the sail."""
    facing = math.radians(facing_deg)
    body = f"""
        const sk = P.buildSkeleton(d.graph, d.snap);
        return P.project(sk, {facing}, 0).figures.map(f => f.id);
    """
    ids = run_js(tmp_path, sprit_sails(rig=rig), body)
    at = [ids.index(fid) for fid in order]
    assert at == sorted(at), (order, at)


SPRIT_STATES = [
    (SailState.SET, 0),
    (SailState.SET, 1),
    (SailState.SET, 2),
    (SailState.GOOSE_WINGED, 0),
    (SailState.LOOSED, 0),
    (SailState.IN_THE_GEAR, 0),
    (SailState.FURLED, 0),
]


@needs_node
@pytest.mark.parametrize("rig", SPRIT_RIGS)
@pytest.mark.parametrize("brace_deg", [0.0, 30.0, -30.0])
def test_every_sprit_sails_foot_stands_above_the_water_in_every_state(tmp_path, brace_deg, rig):
    """Ext §6.5: upright, each sail under the bowsprit and its yard stand clear of the water in
    every state: the spritsail set, reefed once and twice, goose-winged, loosed, in the gear and
    furled, square and braced to its limit either way; the lowest point of each drawn outline,
    its belly and its foot's sag taken, above the sea."""
    states = {f"{s.value}-{r}": sprit_sails(s, r, brace_deg, rig=rig) for s, r in SPRIT_STATES}
    yards, sails = sprit_parts(next(iter(states.values()))["graph"])
    body = """
        const mine = ['spritsail.yard', 'sprit_topsail.yard', 'spritsail', 'sprit_topsail'];
        const out = {};
        Object.keys(d).forEach(k => {
          const sk = P.buildSkeleton(d[k].graph, d[k].snap);
          out[k] = sk.figures.filter(f => mine.includes(f.id)).map(f =>
            [f.id, Math.min(...(f.path ? P.flattenPath(f.path) : f.pts).map(p => p[2]))]);
        });
        return out;
    """
    got = run_js(tmp_path, states, body)
    for name, figs in got.items():
        assert {fid for fid, _low in figs} == {*yards, *sails}, name
        for fid, low in figs:
            assert low > 0.0, (name, fid, low)


@needs_node
@pytest.mark.parametrize("rig", SPRIT_RIGS)
@pytest.mark.parametrize("brace_deg", [0.0, 30.0])
def test_the_braces_lead_up_to_the_fore_top_the_sheets_aft_and_the_lifts_to_the_spars_end(
    tmp_path, brace_deg, rig
):
    """Ext §6.2: the braces of a yard under the bowsprit or the jib-boom lead from its arms up to
    the fore top, the fore mast's head less a metre on its raked line, a little to their own
    side, not level aft (Lavery I30). The spritsail's sheets lead from its clews aft along the
    side a metre abaft the fore mast (I30's sheave in the side), not abreast the
    clew forward of the stem; the sprit topsail's to the spritsail yard's arms, as every
    topsail's to the yard below. Their lifts, as every yard's, from the arms up to the head of
    the spar each hangs on: the bowsprit's end and the jib-boom's. The guys are not drawn."""
    data = sprit_sails(brace_deg=brace_deg, rig=rig)
    got = run_js(tmp_path, data, SPRIT_FIGURES)
    deck = data["graph"]["hull"]["deck_height_m"]
    beam = data["graph"]["hull"]["beam_m"]
    lines = {ln["id"]: ln["pts"] for ln in got["lines"]}
    fore_x, top_z = got["foreTop"]
    yards, sails = sprit_parts(data["graph"])
    for yid in yards:
        on, _hang = SPRIT_HANG[yid]
        yard = got["spars"][yid]
        for side, s in (("starboard", 1.0), ("larboard", -1.0)):
            arm = yard["b"] if s > 0 else yard["a"]
            brace = lines[f"{yid}.brace.{side}"]
            assert brace == [pytest.approx(arm), pytest.approx([fore_x, 0.3 * s, top_z])]
            lift = lines[f"{yid}.lift.{side}"]
            assert lift == [pytest.approx(arm), pytest.approx(got["spars"][on]["b"])]
    assert top_z > got["spars"][yards[-1]]["centre"][2] + 5.0  # up, not level aft
    below = got["spars"]["spritsail.yard"]
    ss = got["sails"]["spritsail"]["corners"]
    for side, s in (("starboard", 1.0), ("larboard", -1.0)):
        sheet = lines[f"spritsail.sheet.{side}"]
        # to half the beam at the datum, or on a hull drawn from her profile to her drawn rail
        # there, which is narrower so far forward (the 64's 6.77 m stood 1.5 m outboard of it) and
        # higher (her datum stood 2.50 m under it, the razee's 1.50 m)
        x = got["foreX"] - 1.0
        lead = [x, s * beam / 2.0, deck]
        if rig != FIXTURE:
            lead = rail_end(data["graph"]["hull"], x, s)
        assert sheet == [pytest.approx(ss[2] if s > 0 else ss[3]), pytest.approx(lead, abs=1e-3)]
        if "sprit_topsail" in sails:
            st = got["sails"]["sprit_topsail"]["corners"]
            sheet = lines[f"sprit_topsail.sheet.{side}"]
            clew, arm = (st[2], below["b"]) if s > 0 else (st[3], below["a"])
            assert sheet == [pytest.approx(clew), pytest.approx(arm)]
    assert not [ln for ln in got["lines"] if ln["cls"] == "guy"]


@needs_node
@pytest.mark.parametrize("rig", SPRIT_RIGS)
@pytest.mark.parametrize("facing_deg", [0.0, 45.0, 90.0])
def test_a_yard_and_sail_under_the_bowsprit_are_sorted_at_their_own_middle(
    tmp_path, facing_deg, rig
):
    """The painter's correction for a mast's rake (package 57) sorts a yard or a sail by where
    its mast stands at its height. A yard under the bowsprit hangs from no mast, and that
    correction would carry it and its sail half its spar's run forward (4.7 m on the fixture):
    each is sorted at its own middle, a yard at its centre and a sail at its centre."""
    facing = math.radians(facing_deg)
    body = f"""
        const sk = P.buildSkeleton(d.graph, d.snap);
        const proj = P.makeProjector({facing}, 0);
        const mine = ['spritsail.yard', 'sprit_topsail.yard', 'spritsail', 'sprit_topsail'];
        const own = {{}};
        sk.figures.filter(f => mine.includes(f.id)).forEach(f => {{
          const at = f.kind === 'sail' ? f.centre : sk.spars[f.id].centre;
          own[f.id] = [f.sortAt || null, proj(at).depth];
        }});
        return P.project(sk, {facing}, 0).figures.filter(f => mine.includes(f.id))
          .map(f => [f.id, f.depth, own[f.id]]);
    """
    data = sprit_sails(rig=rig)
    got = run_js(tmp_path, data, body)
    yards, sails = sprit_parts(data["graph"])
    assert sorted(fid for fid, _depth, _own in got) == sorted(yards + sails)
    for fid, depth, (sort_at, own) in got:
        assert sort_at is None, fid
        assert depth == pytest.approx(own, abs=1e-9), fid


@needs_node
@pytest.mark.parametrize("rig", SPRIT_RIGS)
@pytest.mark.parametrize("facing_deg", [0.0, 45.0, 90.0, 135.0, 225.0])
def test_the_frame_holds_the_yards_under_the_bowsprit_across_states(tmp_path, facing_deg, rig):
    """The fixed scale (spec M3 §9 item 14): `fullRigFrame` reaches each yard's swing about its
    slings, and a sail's foot hanging from it, so every point of the yards under the bowsprit,
    their sails and their lines lies within the frame alone, upright or heeled; and the view's
    scale is the same on either tack, square or braced to the limit either way, set, in the gear
    or furled. The foot's reach is the razee's: with no sprit-topsail yard above it, her spritsail
    set and braced passed the frame by 2 cm, heeled 0.3 rad, seen on the bow or the quarter."""
    states = {
        f"{tack}-{brace}-{state.value}": sprit_sails(state, brace_deg=brace, tack=tack, rig=rig)
        for tack in ("starboard", "larboard")
        for brace in (-30.0, 0.0, 30.0)
        for state in (SailState.SET, SailState.IN_THE_GEAR, SailState.FURLED)
    }
    body = f"""
        const f = {math.radians(facing_deg)};
        const ids = ['spritsail.yard', 'sprit_topsail.yard', 'spritsail', 'sprit_topsail'];
        const mine = g => ids.includes(g.id) || ids.includes(g.of);
        const out = {{}};
        Object.keys(d).forEach(k => {{
          const sk = P.buildSkeleton(d[k].graph, d[k].snap);
          out[k] = {json.dumps(HEELS)}.map(h => {{
            const proj = P.makeProjector(f, h);
            const fr = sk.frame.map(proj);
            const xs = fr.map(p => p.x), ys = fr.map(p => p.y);
            const box = {{minX: Math.min(...xs), maxX: Math.max(...xs),
                          minY: Math.min(...ys), maxY: Math.max(...ys)}};
            let over = -1e9, n = 0;
            sk.figures.filter(mine).forEach(g => {{
              (g.path ? P.flattenPath(g.path) : g.pts).map(proj).forEach(q => {{
                over = Math.max(over, box.minX - q.x, q.x - box.maxX, box.minY - q.y,
                                q.y - box.maxY);
                n += 1;
              }});
            }});
            return {{frame: box, over: over, n: n, bounds: P.project(sk, f, h).bounds}};
          }});
        }});
        return out;
    """
    got = run_js(tmp_path, states, body)
    first = got[next(iter(got))]
    for name, views in got.items():
        for heel, view, same in zip(HEELS, views, first, strict=True):
            assert view["n"] > 10 and view["over"] <= 1e-6, (name, heel, view["over"])
            for k in ("minX", "maxX", "minY", "maxY"):
                assert view["frame"][k] == pytest.approx(same["frame"][k], abs=1e-6), (name, k)
                assert view["bounds"][k] == pytest.approx(same["bounds"][k], abs=1e-6), (name, k)


@needs_node
@pytest.mark.parametrize(
    "path",
    [p for p in PROFILED if p not in {*LEVEL_ROOT_M, *LAID_ON_HER_HEAD, *ONE_PIECE_BOWSPRIT}],
)
def test_on_a_hull_drawn_from_her_profile_the_yards_hang_from_the_bowsprit_as_it_stands(
    tmp_path, path
):
    """The lead's ruling of 2026-10-29: where the file gives a profile, the yards under the
    bowsprit hang from a bowsprit stood from the stem head as long as the file has it, and the
    stand-in of a heel on the datum goes. The fixture's two yards cut on her own bowsprit and
    jib-boom as they stand (`with_sprit_yards`) hang exactly as far under the drawn spars as
    they were cut, at their own stations; the spritsail's foot a metre above the water, the
    sprit topsail's clews at the spritsail yard's arms, the braces up to her fore top: every file
    with a jib-boom (the cutter, the lugger and the smack carry none, nor the tartane, whose éperon
    carries the berthelot alone: Design-Ship-Tartane.md §4.3).

    Package 90, the xebec (the lead's nudge 178, item 3): the rule, not a list of names. A spar
    under the sprit yards stands from the stem head; a level spar, whose file's end gives no rise
    from there (`LEVEL_ROOT_M`, which the level-root test holds to that geometry), carries no
    jib-boom (that test asserts it), and is not cut here: the four above, and the xebec's boomkin
    on her beak. A file whose spar rises and that forgets its jib-boom fails here. Nor is a spar
    that rises in one piece (`ONE_PIECE_BOWSPRIT`, the polacres', the lead's nudge 182), with no
    jib-boom for the sprit topsail's yard: the level-root test holds it to its head sails, each cut
    from her file's corners and tacked on it."""
    assert "jib_boom" in {s["class"] for s in graph_of(path)["spars"]}, path
    graph = with_sprit_yards(path)
    got = run_js(tmp_path, {"graph": graph}, SPRIT_FIGURES)
    deck = graph["hull"]["deck_height_m"]
    chain = head_chain(graph)
    for sid in ("bowsprit", "jib_boom"):
        drawn = [got["spars"][sid]["a"], got["spars"][sid]["b"]]
        assert drawn == [pytest.approx(p, abs=1e-9) for p in chain[sid]], sid
    spars = {s["id"]: s for s in graph["spars"]}
    for yid, (on, hang) in SPRIT_HANG.items():
        yard, drawn = spars[yid], got["spars"][yid]
        at = [yard["x_m"], 0.0, deck + yard["height_m"]]
        assert drawn["centre"] == pytest.approx(at, abs=1e-9)
        assert _on_the_line(*chain[on], at[0]) - at[2] == pytest.approx(hang, abs=1e-6)
    ss = got["sails"]["spritsail"]["corners"]
    assert min(p[2] for p in ss) == pytest.approx(SPRITSAIL_FOOT_ABOVE_WATER_M)
    assert min(p[2] for p in got["sails"]["spritsail"]["path"]) > 0.0
    yard = got["spars"]["spritsail.yard"]
    x, _y, z = yard["centre"]
    st = got["sails"]["sprit_topsail"]["corners"]
    arm = CLEW_SPREAD * yard["half"]
    assert math.dist(st[2], [x, arm, z]) <= 0.1 and math.dist(st[3], [x, -arm, z]) <= 0.1
    fore_x, top_z = got["foreTop"]
    brace = {ln["id"]: ln["pts"] for ln in got["lines"]}["spritsail.yard.brace.starboard"]
    assert brace[1] == pytest.approx([fore_x, 0.3, top_z])


@needs_node
@pytest.mark.parametrize("path", PILOT)
def test_her_headsails_are_tacked_on_the_spars_as_they_are_drawn(tmp_path, path):
    """Indf §3.5 item 9 and Ext §6.2 as built, on her own files: with the file's bowsprit rooted
    on the stem head, the drawn spars pass through the tacks her corners give, within 0.1 m: the
    fore staysail's on the bowsprit, the fore topmast staysail's at its end and the jib's at the
    jib-boom's. Old beside new, the fore staysail's tack on the 64: 0.04 m from the spar at B5.1,
    about 0.6 m at B5.3 with the file's root still on the knighthead's cap, now 0.01 m. The
    razee's heel, lowered 0.12 m to her rail, leaves her bowsprit's end 0.10 m short of the fore
    topmast staysail's tack, within 0.15 m fore and aft."""
    ship = make_ship(path)
    data = ship_state(ship)
    got = run_js(tmp_path, data, SPARS_DRAWN)
    deck = data["graph"]["hull"]["deck_height_m"]
    sails = {s["id"]: s for s in data["graph"]["sails"]}
    for sid, on in (
        ("fore.staysail", "bowsprit"),
        ("fore.topmast_staysail", "bowsprit"),
        ("jib", "jib_boom"),
    ):
        heel, end = got[on]
        x, z = sails[sid]["corners_m"][0]
        assert heel[0] <= x <= end[0] + 0.15, sid
        assert _on_the_line(heel, end, x) == pytest.approx(deck + z, abs=0.1), sid
    assert sails["fore.topmast_staysail"]["corners_m"][0][0] == pytest.approx(
        got["bowsprit"][1][0], abs=0.15
    )
    assert sails["jib"]["corners_m"][0][0] == pytest.approx(got["jib_boom"][1][0], abs=0.15)


@needs_node
@pytest.mark.parametrize("case", WITHOUT_PROFILE)
def test_without_a_profile_the_bowsprit_and_its_booms_stand_as_before(tmp_path, case):
    """A graph with no profile draws its bowsprit from its `x_m` on the datum, rising its
    `height_m`, and the booms on it from its end, as before B5.3 (`head_chain`): every file's graph
    with its profile taken away (`WITHOUT_PROFILE`)."""
    graph = graph_of_case(case)
    got = run_js(tmp_path, {"graph": graph}, SPARS_DRAWN)
    chain = head_chain(graph)
    assert chain
    for sid, (heel, end) in chain.items():
        assert got[sid] == [pytest.approx(heel, abs=1e-12), pytest.approx(end, abs=1e-12)], sid


@needs_node
@pytest.mark.parametrize("rig", SPRIT_RIGS)
def test_the_yards_under_the_bowsprit_as_the_game_serves_them(tmp_path, rig):
    """The rig's world through the game's own doors (`/api/ship`, `/api/state`): the graph
    serves each yard's own `x_m` and its spar, and the drawing takes them as above. As she
    starts, the sprit sails furled on their yards at their stations; then set and the yards
    braced, each yard turned about its slings by the brace the state gives, and the sprit
    topsail's clews at the spritsail yard's arms."""
    pytest.importorskip("fastapi")
    from own_page import PageClient

    from freesail.ui.server import Driver, create_app

    path = write_ship(frigate_with_mizen_yard_doc(), tmp_path) if rig == FIXTURE else rig
    scenario = Scenario(wind_from_deg=0.0, wind_speed_kn=10.0, ship_heading_deg=150.0)
    world = make_world(7, str(path), scenario)
    world.tick()
    with PageClient(create_app(Driver(world))) as client:
        start = {"graph": client.get("/api/ship").json(), "snap": client.get("/api/state").json()}
        yards, sails = sprit_parts(start["graph"])
        for sid in sails:
            world.ship.sails[sid].state = SailState.SET
        for yid in yards:
            world.ship.spars[yid].brace_angle = math.radians(20.0)
        world.tick()
        braced = {"graph": client.get("/api/ship").json(), "snap": client.get("/api/state").json()}
    deck = start["graph"]["hull"]["deck_height_m"]
    spars = {s["id"]: s for s in start["graph"]["spars"]}
    for yid in yards:
        on, _hang = SPRIT_HANG[yid]
        assert spars[yid]["parent"] == on and spars[yid]["x_m"] > spars["bowsprit"]["x_m"]
    furled = run_js(tmp_path, start, SPRIT_FIGURES)
    for yid in yards:
        at = [spars[yid]["x_m"], 0.0, deck + spars[yid]["height_m"]]
        assert furled["spars"][yid]["centre"] == pytest.approx(at)
    assert {sid: s["state"] for sid, s in furled["sails"].items()} == dict.fromkeys(sails, "furled")
    set_ = run_js(tmp_path, braced, SPRIT_FIGURES)
    angle = {s["id"]: s["brace_angle"] for s in braced["snap"]["spars"]}
    for yid in yards:
        yard, th = set_["spars"][yid], angle[yid]
        x, _y, z = yard["centre"]
        assert abs(th) > 0.1
        assert yard["centre"] == pytest.approx(furled["spars"][yid]["centre"])
        want = [x + yard["half"] * math.sin(th), yard["half"] * math.cos(th), z]
        assert yard["b"] == pytest.approx(want)
    assert {sid: s["state"] for sid, s in set_["sails"].items()} == dict.fromkeys(sails, "set")
    if "sprit_topsail" in sails:
        below = set_["spars"]["spritsail.yard"]
        arm = [c + CLEW_SPREAD * (b - c) for c, b in zip(below["centre"], below["b"], strict=True)]
        assert math.dist(set_["sails"]["sprit_topsail"]["corners"][2], arm) <= 0.1


# ---------------------------------------------------------------------------
# Package 75 (B5.5, docs/design/Design-ShipsEngineExtensions.md §17.6): the driver of the 64 and
# the 74, on the fixture `frigate_with_driver()` (tests/rig_fixtures.py) and on the 64's own file
# ---------------------------------------------------------------------------

DRIVER = "mizzen.driver"
DRIVER_BOOM = "mizzen.boom"
GEAR_DEPTH = 0.35  # client/projection.js: IN_GEAR_DEPTH
# client/projection.js: BOOM_STEEVE. Every boom on a hull drawn from her profile is topped up this
# much above the level from its jaws (the owner's word of 2026-11-05), a drawing rule: no file
# moves and the physics reads none of it. A graph with no profile lays it level, as before.
BOOM_STEEVE_DEG = 3.0
# The driver's clew, on that boom's line at the file's foot from the jaws, stands this far above the
# file's clew corner at no sheet, metres: its foot 16.57 m on the fixture, 16.58 m on the 64, times
# the steeve's sine (measured 0.867 and 0.868); 0.02-0.03 m forward of it. The drawing departs from
# the file there, recorded, not hidden: its tack, throat and peak stay the file's.
DRIVER_CLEW_RISE_M = 0.87


def boom_end(jaws: list, length: float, swing: float = 0.0, lee: float = 1.0) -> list:
    """Where a boom `length` long ends on a hull drawn from her profile (or a point that far along
    it): from its jaws, swung `swing` off the centreline aft to the side `lee` (+1 starboard), and
    topped up BOOM_STEEVE_DEG above the level."""
    up = math.radians(BOOM_STEEVE_DEG)
    run = length * math.cos(up)
    return [
        jaws[0] - run * math.cos(swing),
        jaws[1] + lee * run * math.sin(swing),
        jaws[2] + length * math.sin(up),
    ]


def driver_doc(rig: str, rigged_out: bool | None = False) -> dict:
    """The fixture's document with the driver in the sail room, or the file `rig`'s, its boom
    filing `rigged_out`, or no key at all with None. False is what `mizen_yard.driver()` files
    (Ext §17.11, B1's regeneration), given here so that a case on her own file reads the same
    before that regeneration and after it."""
    if rig == FIXTURE:
        doc = frigate_with_driver_doc()
    else:
        doc = yaml.safe_load((ROOT / rig).read_text(encoding="utf-8"))
    boom = next(s for s in doc["spars"] if s["id"] == DRIVER_BOOM)
    boom.pop("rigged_out", None)
    if rigged_out is not None:
        boom["rigged_out"] = rigged_out
    return doc


def driver_ship(rig: str, bent: bool, key: bool = True):
    """`frigate_with_driver(bent)`, or the file `rig`: the driver bent in the course's place with
    the boom rigged out, the course in the sail room, or as she is filed with the driver in the
    sail room and the boom rigged in. `key` false: the boom files no `rigged_out`, and stands out
    all the voyage (Ext §17.11's toggle)."""
    if rig == FIXTURE and key:
        return frigate_with_driver(bent)
    ship = attach_systems(ship_from_dict(driver_doc(rig, False if key else None), rig))
    if bent:
        ship.sails[MIZEN_COURSE].state = SailState.UNBENT
        ship.sails[DRIVER].state = SailState.FURLED
        ship.spars[DRIVER_BOOM].rigged_out = True
    return ship


def driver_by_the_wind(
    tack: str,
    sheet_deg: float = 30.0,
    state: SailState = SailState.SET,
    bent: bool = True,
    rig: str = FIXTURE,
    key: bool = True,
) -> dict:
    """`driver_ship(rig, bent, key)` under plain sail on `tack`, her after sail in `state` and
    sheeted `sheet_deg` off the centreline: the driver bent in the course's place, or the course
    with the driver in the sail room. The graph and snapshot."""
    ship = driver_ship(rig, bent, key)
    for sid in ship.groups["plain sail"]:
        if ship.sails[sid].state is not SailState.UNBENT:
            ship.sails[sid].state = SailState.SET
    after = ship.sails[DRIVER if bent else MIZEN_COURSE]
    set_sheet_angle(ship, after, math.radians(sheet_deg))
    after.state = state
    awa = math.radians(60.0) * (1.0 if tack == "starboard" else -1.0)
    return ship_state(ship, awa=awa, tack=tack)


# The mizen yard, the boom, the two after sails, the driver yard and the lines of the yard, the
# boom and the two sails, as drawn: `DRIVER_FIGURES` of one state, `DRIVER_STATES` of each of
# several. `jaws` and `boomEnd` are where the boom is placed, drawn or not; `boom` its figures.
DRIVER_DRAWN = """
    function drawn(g) {
      const sk = P.buildSkeleton(g.graph, g.snap);
      const y = sk.spars['mizzen.yard'], b = sk.spars['mizzen.boom'];
      const sail = id => {
        const f = sk.figures.find(x => x.kind === 'sail' && x.id === id);
        return f ? {state: f.state, corners: f.corners, path: P.flattenPath(f.path)} : null;
      };
      return {
        heel: y.a, peak: y.b, truss: y.truss, jaws: b.a, boomEnd: b.b,
        boom: sk.figures.filter(f => f.kind === 'spar' && f.id === 'mizzen.boom')
          .map(f => ({state: f.state, pts: f.pts})),
        driver: sail('mizzen.driver'), course: sail('mizzen.course'),
        driverYards: sk.figures.filter(f => f.cls === 'driver_yard')
          .map(f => ({kind: f.kind, id: f.id, of: f.of, pts: f.pts})),
        lines: sk.figures.filter(f => f.kind === 'line' &&
          ['mizzen.yard', 'mizzen.boom', 'mizzen.course', 'mizzen.driver'].includes(f.of))
          .map(f => ({id: f.id, cls: f.cls, pts: f.pts})),
      };
    }
"""
DRIVER_FIGURES = DRIVER_DRAWN + "return drawn(d);"
DRIVER_STATES = (
    DRIVER_DRAWN
    + "const each = {}; Object.keys(d).forEach(k => { each[k] = drawn(d[k]); }); return each;"
)


def _driver_file(graph: dict) -> tuple[list, dict, float]:
    """The driver's file corners [tack, throat, peak, clew] in ship coordinates, its boom's
    entry and the deck's height."""
    deck = graph["hull"]["deck_height_m"]
    sail = next(s for s in graph["sails"] if s["id"] == DRIVER)
    boom = next(s for s in graph["spars"] if s["id"] == DRIVER_BOOM)
    return [[q[0], 0.0, deck + q[1]] for q in sail["corners_m"]], boom, deck


def _sheet_of(data: dict, sid: str) -> float:
    """The sheet's angle the snapshot gives a sail, unsigned."""
    return abs(next(s["sheet_angle"] for s in data["snap"]["sails"] if s["id"] == sid))


def _unit(a: list, b: list) -> list:
    d = [q - p for p, q in zip(a, b, strict=True)]
    n = math.hypot(*d)
    return [c / n for c in d]


def _swung_deg(p: list, q: list, origin: list, axis: list) -> float:
    """The angle between p's and q's offsets square to the line through `origin` along `axis`."""
    off_p, off_q = _off_the_line(p, origin, axis), _off_the_line(q, origin, axis)
    cos = sum(a * b for a, b in zip(off_p, off_q, strict=True)) / (
        math.hypot(*off_p) * math.hypot(*off_q)
    )
    return math.degrees(math.acos(max(-1.0, min(cos, 1.0))))


def _abaft_the_mast(graph: dict):
    """How far a point lies from the mizzen mast's raked line at its own height, level."""
    origin, axis = _mast_line(graph)
    deck = graph["hull"]["deck_height_m"]
    return lambda p: math.hypot(p[0] - (origin[0] + axis[0] / axis[2] * (p[2] - deck)), p[1])


@needs_node
@pytest.mark.parametrize("rig", MIZEN_RIGS)
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_the_driver_is_swung_about_the_mast_its_foot_along_its_boom(tmp_path, tack, rig):
    """Ext §17.6: the driver in §6.1's branch for a sail cut at the mast, with its boom. Its
    throat and peak are swung whole about the mast by the sheet's angle to the sheet's side,
    each as far from the mast and from the other as the file has them. The boom is swung about
    its jaws on the mast, topped up BOOM_STEEVE_DEG above the level, to the same side by the same
    angle (`sheetAngleOf` takes the driver bent). The tack is at the boom's jaws, within 0.1 m of
    the file's tack on the mast, and the clew along the boom at the file's foot from the jaws, to
    leeward. Old beside new, the boom topped up (the owner's word of 2026-11-05): its end level
    with its jaws, 6.34 m above the fixture's water-line and 9.69 m above the 64's, to 1.04 m above
    them, 7.38 m and 10.73 m; the clew with it, 6.34 m to 7.21 m and 9.69 m to 10.56 m."""
    data = driver_by_the_wind(tack, rig=rig)
    got = run_js(tmp_path, data, DRIVER_FIGURES)
    file, boom, deck = _driver_file(data["graph"])
    origin, axis = _mast_line(data["graph"])
    lee = 1.0 if tack == "larboard" else -1.0  # +1 starboard
    sheet = _sheet_of(data, DRIVER)
    assert math.degrees(sheet) == pytest.approx(30.0, abs=1e-6)
    throat, peak, clew, tack_pt = got["driver"]["corners"]
    for p, q in ((throat, file[1]), (peak, file[2])):
        off_p, off_q = _off_the_line(p, origin, axis), _off_the_line(q, origin, axis)
        assert math.hypot(*off_p) == pytest.approx(math.hypot(*off_q), abs=1e-6)
    assert math.dist(throat, peak) == pytest.approx(math.dist(file[1], file[2]), abs=1e-6)
    assert _swung_deg(peak, file[2], origin, axis) == pytest.approx(math.degrees(sheet), abs=1e-6)
    assert peak[1] * lee > 0.5  # the peak to leeward
    jaws_z = deck + boom["height_m"]
    jaws_x = origin[0] + axis[0] / axis[2] * (jaws_z - deck)
    length = boom["length_m"]
    assert got["jaws"] == [pytest.approx(jaws_x), 0.0, pytest.approx(jaws_z)]
    assert got["boomEnd"] == pytest.approx(boom_end([jaws_x, 0.0, jaws_z], length, sheet, lee))
    assert tack_pt == pytest.approx(got["jaws"]) and math.dist(tack_pt, file[0]) <= 0.1
    assert _off_the_segment(clew, got["jaws"], got["boomEnd"]) == pytest.approx(0.0, abs=1e-9)
    assert math.dist(clew, tack_pt) == pytest.approx(math.dist(file[0], file[3]), abs=1e-6)
    assert clew[1] * lee > 0.5  # the clew to leeward


@needs_node
@pytest.mark.parametrize("rig", MIZEN_RIGS)
def test_the_driver_unswung_lies_on_its_files_corners_and_takes_no_reef(tmp_path, rig):
    """With its sheet at no angle the driver lies in the fore-and-aft plane on the file's
    corners: the throat and the peak to the millimetre, and the tack, taken from the boom's jaws,
    within 0.1 m (Ext §17.6, §17.2's cut). Its clew, taken from the boom, lies on the boom's line
    at the file's foot from the jaws, which the steeve lifts off the file's corner by
    `DRIVER_CLEW_RISE_M`. Old beside new, the boom topped up (the owner's word of 2026-11-05): the
    clew on the file's corner within 0.1 m (drawn 3 mm off it) to 0.87 m above it and 0.02-0.03 m
    forward, on both rigs; the drawing departs from the file there, recorded. No reef is drawn: a
    reef in the snapshot, which the engine never gives the driver (Steel names no band in it),
    moves nothing."""
    data = driver_by_the_wind("larboard", rig=rig)
    snap = next(s for s in data["snap"]["sails"] if s["id"] == DRIVER)
    snap["sheet_angle"] = 0.0
    got = run_js(tmp_path, data, DRIVER_FIGURES)
    file, _boom, _deck = _driver_file(data["graph"])
    drawn = [got["driver"]["corners"][i] for i in (3, 0, 1, 2)]  # tack, throat, peak, clew
    for i, (p, q) in enumerate(zip(drawn[:3], file[:3], strict=True)):
        assert math.dist(p, q) <= (1e-3 if i in (1, 2) else 0.1), i
    clew, filed = drawn[3], file[3]
    assert clew == pytest.approx(boom_end(got["jaws"], math.dist(file[0], filed)), abs=1e-9)
    assert clew[2] - filed[2] == pytest.approx(DRIVER_CLEW_RISE_M, abs=0.005)
    assert clew[0] - filed[0] == pytest.approx(0.02, abs=0.01) and clew[1] == filed[1] == 0.0
    snap["reefs"] = 1
    assert run_js(tmp_path, data, DRIVER_FIGURES)["driver"] == got["driver"]


@needs_node
@pytest.mark.parametrize("rig", MIZEN_RIGS)
def test_the_head_runs_along_the_yards_line_and_on_along_the_driver_yard(tmp_path, rig):
    """Ext §17.6, on §17.2's cut: the driver's head runs straight from the throat, at the yard's
    truss within 0.1 m, along the mizen yard's line to the sail's peak, which lies on that line
    within 0.1 m and beyond the yard's peak by what the file's head has over the course's.
    Beyond the yard's peak the head is drawn on Steel's driver yard, a spar line drawn with the
    sail (its id, of class `driver_yard`) from the yard's peak to the driver's: no more than
    two-thirds of the driver yard, whose inner part lies along the mizen yard and is drawn as
    it. Set, in the gear and furled alike; with the course bent, none."""
    states = {
        st.value: driver_by_the_wind("larboard", state=st, rig=rig)
        for st in (SailState.SET, SailState.IN_THE_GEAR, SailState.FURLED)
    }
    states["course"] = driver_by_the_wind("larboard", bent=False, rig=rig)
    got = run_js(tmp_path, states, DRIVER_STATES)
    set_ = got["set"]
    truss, ypeak = set_["truss"], set_["peak"]
    throat, peak = set_["driver"]["corners"][:2]
    assert math.dist(throat, truss) <= 0.1
    assert math.hypot(*_off_the_line(peak, truss, _unit(truss, ypeak))) <= 0.1
    file, _boom, deck = _driver_file(states["set"]["graph"])
    course, _yard, _deck = _course_and_yard(states["set"]["graph"])
    course_peak = [course["corners_m"][2][0], 0.0, deck + course["corners_m"][2][1]]
    # the truss is on the mast's line, about which both are swung: each peak as far from it as
    # in the file
    beyond = math.dist(peak, truss) - math.dist(ypeak, truss)
    assert beyond == pytest.approx(
        math.dist(file[2], truss) - math.dist(course_peak, truss), abs=1e-6
    )
    assert 0.0 < beyond <= 2.0 / 3.0 * DRIVER_YARD_M
    for name in ("set", "in_the_gear", "furled"):
        assert got[name]["driverYards"] == [
            {
                "kind": "spar",
                "id": DRIVER,
                "of": DRIVER,
                "pts": [pytest.approx(ypeak), pytest.approx(peak)],
            }
        ], name
    assert got["course"]["driverYards"] == [] and got["course"]["driver"] is None


@needs_node
@pytest.mark.parametrize("rig", MIZEN_RIGS)
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_the_yard_lies_on_the_courses_line_whichever_sail_is_bent(tmp_path, tack, rig):
    """Ext §17.6, B5.2's open item: the mizen yard is laid on the course's corners, the sail cut
    at the mast that names no boom, whether the course is bent or in the sail room, and swung by
    the sheet of the sail bent on it. With the driver bent and sheeted as the course was, the
    yard stands exactly where it stood with the course, set, in the gear or furled, at any
    sheet; at no sheet, on the course's file line, its peak at the course's peak. Laid on the
    bent sail's corners (`sailOnYard`), as B5.2 had it, its after part would run out to the
    driver's peak."""
    states = {}
    for sheet in (18.0, 45.0, 85.0):
        for st in (SailState.SET, SailState.IN_THE_GEAR, SailState.FURLED):
            for bent in (True, False):
                states[f"{sheet}-{st.value}-{bent}"] = driver_by_the_wind(
                    tack, sheet, st, bent, rig
                )
    still = driver_by_the_wind(tack, rig=rig)
    next(s for s in still["snap"]["sails"] if s["id"] == DRIVER)["sheet_angle"] = 0.0
    states["no sheet"] = still
    got = run_js(tmp_path, states, DRIVER_STATES)
    pairs = 0
    for key, drawn in got.items():
        if not key.endswith("-True"):
            continue
        course = got[key.removesuffix("True") + "False"]
        assert drawn["driver"] is not None and drawn["course"] is None, key
        assert course["course"] is not None and course["driver"] is None, key
        for end in ("heel", "truss", "peak"):
            assert drawn[end] == pytest.approx(course[end], abs=1e-9), (key, end)
        pairs += 1
    assert pairs == 9
    sail, yard, deck = _course_and_yard(still["graph"])
    peak = sail["corners_m"][2]
    unswung = got["no sheet"]
    assert unswung["peak"] == pytest.approx([peak[0], 0.0, deck + peak[1]], abs=1e-9)
    assert unswung["heel"][1] == pytest.approx(0.0, abs=1e-12)
    assert math.dist(unswung["heel"], unswung["peak"]) == pytest.approx(yard["length_m"])


@needs_node
@pytest.mark.parametrize("rig", MIZEN_RIGS)
def test_the_boom_rigged_in_is_not_drawn_with_the_driver_in_the_sail_room(tmp_path, rig):
    """Ext §17.11, which replaces §17.6's "the boom lies amidships" and closes §17.10 item 10.
    With the driver in the sail room the boom is rigged in: there is no figure of it, nor of its
    sheet, whatever the course's sheet, as a spare on the booms is not drawn, and nothing of the
    driver. **Old beside new**, the course set with the driver in the sail room: old (B5.5, this
    case as `test_the_boom_lies_amidships_...`), a spar drawn level from its jaws, amidships,
    19.9 m aft, its jaws 1.5 m up the course's laced luff on the fixture; new, no spar. It is still
    placed there, which is how its swing stays in the frame. With the driver bent it is drawn as
    B5.5 drew it, to the driver's sheet's side by its angle, set or furled (`sheetAngleOf`), and
    topped up BOOM_STEEVE_DEG as every boom on a hull drawn from her profile. Old beside new, the
    boom topped up (the owner's word of 2026-11-05), placed and drawn alike: its end level with its
    jaws, to 1.04 m above them, 6.34 to 7.38 m on the fixture and 9.69 to 10.73 m on the 64."""
    states = {
        "room": driver_by_the_wind("larboard", 45.0, bent=False, rig=rig),
        "set": driver_by_the_wind("larboard", 45.0, rig=rig),
        "furled": driver_by_the_wind("larboard", 45.0, SailState.FURLED, rig=rig),
    }
    got = run_js(tmp_path, states, DRIVER_STATES)
    _file, boom, _deck = _driver_file(states["room"]["graph"])
    length = boom["length_m"]
    room = got["room"]
    assert math.degrees(_sheet_of(states["room"], MIZEN_COURSE)) == pytest.approx(45.0)
    assert boom["rigged_out"] is False and room["boom"] == []
    assert room["boomEnd"] == pytest.approx(boom_end(room["jaws"], length))
    assert room["course"]["state"] == "set" and room["driver"] is None
    assert not room["driverYards"]
    assert not [ln for ln in room["lines"] if ln["id"].startswith((DRIVER, DRIVER_BOOM))]
    assert [ln["cls"] for ln in room["lines"] if ln["id"].startswith(MIZEN_COURSE)] == ["sheet"]
    for name in ("set", "furled"):
        sheet = _sheet_of(states[name], DRIVER)
        assert math.degrees(sheet) == pytest.approx(45.0)
        jaws, end = got[name]["jaws"], got[name]["boomEnd"]
        assert jaws == pytest.approx(room["jaws"])
        # on the larboard tack the sheet's side is to starboard
        assert end == pytest.approx(boom_end(jaws, length, sheet)), name
        (figure,) = got[name]["boom"]
        assert figure["pts"] == [pytest.approx(jaws), pytest.approx(end)], name


@needs_node
@pytest.mark.parametrize("rig", MIZEN_RIGS)
def test_a_drivers_boom_with_no_key_on_its_file_stands_as_b5_5_drew_it(tmp_path, rig):
    """Ext §17.11's toggle, "no file moves until it carries it". A driver's boom whose file does
    not say `rigged_out` is served true all the voyage, and is drawn as B5.5 drew it: amidships
    from its jaws, whatever the course's sheet, with the driver in the sail room (the figure the
    case above moved); topped up BOOM_STEEVE_DEG from them as every boom on a hull drawn from her
    profile (old beside new, the owner's word of 2026-11-05: level at its jaws, to its end 1.04 m
    above them). With the driver bent, nothing of the whole drawing differs between no key and the
    boom rigged out: everything, its frame too, equal to the last figure."""
    room = driver_by_the_wind("larboard", 45.0, bent=False, rig=rig, key=False)
    states = {"room": room}
    for state in (SailState.SET, SailState.IN_THE_GEAR, SailState.FURLED):
        for key in (True, False):
            states[f"{state.value}-{key}"] = driver_by_the_wind(
                "larboard", 45.0, state, rig=rig, key=key
            )
    body = (
        DRIVER_DRAWN
        + """
        const whole = g => {
          const sk = P.buildSkeleton(g.graph, g.snap);
          return JSON.stringify({figures: sk.figures, frame: sk.frame});
        };
        const each = {};
        Object.keys(d).forEach(k => { each[k] = {drawn: drawn(d[k]), whole: whole(d[k])}; });
        return each;
    """
    )
    got = run_js(tmp_path, states, body)
    _file, boom, _deck = _driver_file(room["graph"])
    assert boom["rigged_out"] is True
    drawn = got["room"]["drawn"]
    jaws = drawn["jaws"]
    (figure,) = drawn["boom"]
    assert figure["pts"] == [pytest.approx(jaws), pytest.approx(boom_end(jaws, boom["length_m"]))]
    assert drawn["course"]["state"] == "set" and drawn["driver"] is None
    for state in (SailState.SET, SailState.IN_THE_GEAR, SailState.FURLED):
        assert got[f"{state.value}-True"]["whole"] == got[f"{state.value}-False"]["whole"], state


@needs_node
@pytest.mark.parametrize("path", EVERY_SHIP)
def test_only_a_drivers_boom_goes_from_the_drawing_when_it_is_rigged_in(tmp_path, path):
    """The rule's key, every file: `rigged_out` false on a boom that a lateen cut at the mast
    names. Every boom of every file is served rigged in, as no file can say of a gaff sail's (the
    schema refuses it). A gaff sail's boom is drawn where it was, the whole drawing equal to the
    last figure; only a driver's goes, the 64's and the 74's (package 75, B7) of the files, and
    every other spar, a studding sail boom rigged in among them, keeps its figure."""
    served = ship_state(make_ship(path))
    rigged_in = json.loads(json.dumps(served))
    booms = {s["id"] for s in served["graph"]["spars"] if s["class"] == "boom"}
    for s in rigged_in["graph"]["spars"] + rigged_in["snap"]["spars"]:
        if s["id"] in booms:
            s["rigged_out"] = False
    body = """
        const out = {};
        Object.keys(d).forEach(k => {
          const sk = P.buildSkeleton(d[k].graph, d[k].snap);
          out[k] = {
            spars: sk.figures.filter(f => f.kind === 'spar').map(f => f.id),
            whole: JSON.stringify({figures: sk.figures, frame: sk.frame}),
          };
        });
        return out;
    """
    got = run_js(tmp_path, {"served": served, "rigged_in": rigged_in}, body)
    every = {s["id"] for s in served["graph"]["spars"]}
    of_a_cut = {
        s["roles"]["boom"]
        for s in served["graph"]["sails"]
        if s.get("cut_at_mast") and "boom" in s["roles"]
    }
    assert set(got["rigged_in"]["spars"]) == every - of_a_cut
    assert of_a_cut == ({DRIVER_BOOM} if path in LATEEN_DRIVEN else set())
    if not of_a_cut:
        assert got["rigged_in"]["whole"] == got["served"]["whole"]


@needs_node
def test_the_boom_rigged_in_is_read_from_the_state_then_from_the_graph(tmp_path):
    """Served `rigged_out`, the snapshot's before the graph's, and the graph's in a static
    drawing with no snapshot (`buildSkeleton(graph, null)`), each both ways. A bent driver on a
    boom rigged in, which only a boom carried away on the booms in its own phase leaves
    (test_driver.py, `test_a_boom_carried_away_in_its_own_phase_is_passed_over`): the sail is drawn,
    its foot where the boom is placed, with no boom and no sheet, for it has no end to be rove
    through; a sheet from a spar not drawn would stand in the air. A wreck of the boom follows the
    same rule, drawn out and not drawn in; cleared, not drawn either way, as every wreck. Only a
    served false takes it away: a graph and a state that say nothing of it, as no door of the game
    does, leave it standing."""
    out = driver_by_the_wind("larboard", 30.0, rig=FIXTURE)
    room = driver_by_the_wind("larboard", 30.0, bent=False, rig=FIXTURE)

    def served(data: dict, rigged_out: bool, state: str = "sound") -> dict:
        data = json.loads(json.dumps(data))
        spar = next(s for s in data["snap"]["spars"] if s["id"] == DRIVER_BOOM)
        spar["rigged_out"], spar["state"] = rigged_out, state
        return data

    unsaid = json.loads(json.dumps(room))
    for spar in unsaid["graph"]["spars"] + unsaid["snap"]["spars"]:
        if spar["id"] == DRIVER_BOOM:
            del spar["rigged_out"]
    states = {
        "bent, in": served(out, False),
        "room, out": served(room, True),
        "wreck, out": served(out, True, "wrecked"),
        "wreck, in": served(out, False, "wrecked"),
        "cleared, out": served(out, True, "cleared"),
        "out": out,
        "static, out": {"graph": out["graph"], "snap": None},
        "static, in": {"graph": room["graph"], "snap": None},
        "unsaid": unsaid,
    }
    got = run_js(tmp_path, states, DRIVER_STATES)

    def sheets(name: str) -> list:
        return [ln for ln in got[name]["lines"] if ln["id"] == f"{DRIVER}.sheet"]

    assert got["bent, in"]["boom"] == [] and sheets("bent, in") == []
    assert got["bent, in"]["driver"]["state"] == "set"
    assert got["bent, in"]["driver"]["corners"] == got["out"]["driver"]["corners"]
    assert len(got["out"]["boom"]) == 1 and len(sheets("out")) == 1
    assert len(got["room, out"]["boom"]) == 1 and got["room, out"]["driver"] is None
    assert [f["state"] for f in got["wreck, out"]["boom"]] == ["wrecked"]
    assert got["wreck, in"]["boom"] == [] and got["cleared, out"]["boom"] == []
    assert len(got["static, out"]["boom"]) == 1 and got["static, in"]["boom"] == []
    assert len(got["unsaid"]["boom"]) == 1


@needs_node
@pytest.mark.parametrize("rig", MIZEN_RIGS)
def test_the_driver_is_brailed_to_the_mast_and_furled_along_its_head(tmp_path, rig):
    """Ext §17.6: in the gear the driver is brailed to the mast as the course is, gathered to the
    mast and up under the yard, its foot hauled up the mast and its leech in along the head by
    the gear's depth (IN_GEAR_DEPTH, 0.35); furled, it is a bundle along its whole head, the
    yard's after part and the driver yard, aloft, out to its own peak. Its one sheet is rove
    through the boom's end, its tackle to the taffrail: it is drawn from the boom's end to the
    taffrail on the centreline, set or in the gear, and furled not at all. The yard and the boom
    stay where they were."""
    states = {
        st.value: driver_by_the_wind("larboard", state=st, rig=rig)
        for st in (SailState.SET, SailState.IN_THE_GEAR, SailState.FURLED)
    }
    got = run_js(tmp_path, states, DRIVER_STATES)
    graph = states["set"]["graph"]
    abaft = _abaft_the_mast(graph)
    set_, gear, furled = got["set"], got["in_the_gear"], got["furled"]
    for drawn in (gear, furled):
        for end in ("heel", "truss", "peak", "jaws", "boomEnd"):
            assert drawn[end] == pytest.approx(set_[end]), end
    throat, peak, _clew, tack_pt = set_["driver"]["corners"]
    luff = throat[2] - tack_pt[2]
    assert min(p[2] for p in set_["driver"]["path"]) < throat[2] - 0.9 * luff  # set: to its foot
    assert gear["driver"]["state"] == "in_the_gear"
    for p in gear["driver"]["path"]:
        assert p[2] >= throat[2] - GEAR_DEPTH * luff - 1e-3
        assert abaft(p) <= GEAR_DEPTH * abaft(peak) + 0.8 + 1e-3
    assert furled["driver"]["state"] == "furled"
    assert max(_off_the_segment(p, throat, peak) for p in furled["driver"]["path"]) <= 0.35 + 1e-6
    # the bundle runs the head's whole length, out to the driver's peak on the driver yard, not
    # only the yard's after part as Ext §17.6 words it: the head is laced to both spars, and the
    # driver yard stays aloft while the sail is bent (judgement, B5.5). Ended at the yard's peak
    # it passed the bound above
    reach = max(math.dist(p, throat) for p in furled["driver"]["path"])
    assert reach == pytest.approx(math.dist(throat, peak), abs=1e-6)
    assert reach > math.dist(throat, set_["peak"]) + 1.0
    taffrail = taffrail_of(graph)
    for drawn in (set_, gear):
        (sheet,) = [ln for ln in drawn["lines"] if ln["cls"] == "sheet"]
        assert sheet["id"] == f"{DRIVER}.sheet"
        assert sheet["pts"] == [pytest.approx(drawn["boomEnd"]), pytest.approx(taffrail)]
    assert not [ln for ln in furled["lines"] if ln["cls"] == "sheet"]  # furled: none drawn


@needs_node
@pytest.mark.parametrize("bent", [False, True])
@pytest.mark.parametrize("state", [SailState.SET, SailState.IN_THE_GEAR])
def test_her_after_sails_sheets_lead_to_her_own_taffrail(tmp_path, bent, state):
    """Ext §6.1 and §17.6 on the 64's own file: the course's sheet from its clew and the driver's
    from its boom's end, each to the rail's after end on her profile, on her centreline, not to
    the stern of a hull drawn without one, 2.97 m farther forward and 5.25 m lower."""
    data = driver_by_the_wind("larboard", state=state, bent=bent, rig=SIXTY_FOUR)
    got = run_js(tmp_path, data, DRIVER_FIGURES)
    hull = data["graph"]["hull"]
    rail = hull["profile"]["rail_m"][0]
    (sheet,) = [ln["pts"] for ln in got["lines"] if ln["cls"] == "sheet"]
    assert sheet[1] == pytest.approx([rail[0], 0.0, rail[1]], abs=1e-9)
    assert rail[0] == pytest.approx(-28.35, abs=0.01) and rail[1] == pytest.approx(8.53, abs=0.01)
    stern = [-0.52 * hull["length_waterline_m"], 0.0, 1.02 * hull["deck_height_m"]]
    assert sheet[1][0] - stern[0] == pytest.approx(-2.97, abs=0.01)
    assert sheet[1][2] - stern[2] == pytest.approx(5.25, abs=0.01)
    if bent:
        assert sheet[0] == pytest.approx(got["boomEnd"])
    elif state is SailState.SET:
        assert sheet[0] == pytest.approx(got["course"]["corners"][2])


# Each file's gaff sail on a boom (the 64's driver has its own cases, the lugger no boom; the
# *Neufchatel*'s fore gaff sail is boomless, her mainsail on the main boom)
BOOM_SAIL = {
    RAZEE: "mizzen.spanker",
    FRIGATE: "mizzen.spanker",
    BRIG: "main.spanker",
    MERCHANT_BRIG: "main.spanker",
    CUTTER: "main.sail",
    SMACK: "main.sail",
    SCHOONER: "main.sail",
    PRIVATEER: "main.sail",
    NEUFCHATEL: "main.sail",
    DIANA: "mizzen.spanker",
}
# The files with no boom, so no gaff sail on one: the lugger's lugs, and the bilander's settee on
# her main and her square sails and staysails (package 75, B4), each sheeted to the rail, a block
# or the yard below; and the *Concepción*'s, her mizen course on its lateen yard set boomless, her
# file filing no driver (package 90, Con-D §4; old: the lugger and the bilander); and the
# tartane's two whole lateens, her square sails and her jib (package 90), none on a boom
# (Design-Ship-Tartane.md §4); and the polacre's two whole lateens, her square sails and her head
# sails (package 90), none on a boom, her mizen lateen's sheet through the end of a short boom over
# her transom, an outrigger as the tartane's, filed as no spar (Design-Ship-Polacre.md §4.4); and
# the xebec's three whole lateens (package 90), none on a boom (Design-Ship-Xebec.md §4.2)
NO_BOOM = {LUGGER, BILANDER, CONCEPCION, *TARTANES, *POLACRES, *XEBECS}
# Across those states the frame itself is one on every file but the smack's: the top of it there
# is her gaff's peak as that stands sheeted, 0.09 m higher at 85 degrees heeled 0.3 rad. A gaff's,
# and no boom's, and as before her lines: recorded.
FRAME_STILL_MOVES_M = {SMACK: 0.092}
# And the schooners' ringtail, her boom sheeted 85 degrees and heeled 0.15 rad, bellies 0.29 m
# past the frame, in a state she does not sail: recorded. Every other file's stands within it.
RINGTAIL_PAST_THE_FRAME_M = {SCHOONER: 0.29, PRIVATEER: 0.29}
# How far the view's bounds moved as that sail was sheeted or she tacked, with its boom reached in
# the frame's four directions alone (the lead's "the eight taking it at SW-2's pictures"), metres,
# at the views below: old, each file with its profile taken away; new, on her own lines, none.
FRAME_MOVED_OLD_M = {
    RAZEE: 7.38,
    FRIGATE: 5.59,
    BRIG: 4.92,
    MERCHANT_BRIG: 4.92,
    CUTTER: 4.25,
    SMACK: 3.13,
    SCHOONER: 6.97,
    PRIVATEER: 6.97,
    NEUFCHATEL: 5.73,  # measured at her landing (B2)
    DIANA: 4.86,
}
# Old, the sheet's end abaft her taffrail in the air by that sail's clew two metres aft, by the
# sheet at 18 degrees on the larboard tack: x (old, new) metres. New, the taffrail on the
# centreline.
SHEET_END_X_M = {
    RAZEE: (-37.48, -27.51),
    FRIGATE: (-30.93, -25.27),
    BRIG: (-22.00, -16.47),
    MERCHANT_BRIG: (-22.00, -16.47),
    CUTTER: (-14.43, -9.51),
    SMACK: (-10.43, -7.09),
    SCHOONER: (-22.11, -15.32),
    PRIVATEER: (-22.11, -15.32),
    NEUFCHATEL: (-24.72, -17.96),  # measured at her landing (B2)
    DIANA: (-24.05, -18.63),  # measured at her landing (package 90)
}


def on_her_boom(path: str, tack: str, sheet_deg: float, ringtail: bool = False) -> dict:
    """The file under plain sail on `tack`, her gaff sail on its boom set and sheeted `sheet_deg`
    off the centreline, with or without the ringtail set on its boom run out, where she carries
    one: the graph and snapshot."""
    ship = make_ship(path)
    for sid in ship.groups["plain sail"]:
        ship.sails[sid].state = SailState.SET
    sail = ship.sails[BOOM_SAIL[path]]
    sail.state = SailState.SET
    set_sheet_angle(ship, sail, math.radians(sheet_deg))
    data = ship_state(
        ship, awa=math.radians(60.0) * (1.0 if tack == "starboard" else -1.0), tack=tack
    )
    if ringtail:
        snap = next(s for s in data["snap"]["sails"] if s["id"] == "ringtail")
        snap["state"] = "set"
        boom = next(s for s in data["snap"]["spars"] if s["id"] == "ringtail_boom")
        boom["rigged_out"] = True
    return data


@needs_node
@pytest.mark.parametrize("path", list(BOOM_SAIL))
def test_the_frame_holds_her_boom_across_states_old_beside_new(tmp_path, path):
    """The fixed scale, every file with a gaff sail on a boom: the razee's boom is as long as the
    64's driver's, 19.9 m, and over her stern by 9 m. Reached in the frame's four directions alone
    it moved the bounds seen on the quarter by 7.4 m as it was sheeted or she tacked (the frigate's
    by 5.6 m), so on a hull drawn from her profile every boom's swing is reached every way, the
    ringtail boom's with it. The view's scale is the same on either tack, at any sheet, with the
    ringtail set or not, and every point of the boom, the gaff, the two sails and their lines
    within it. The bounds are held in what the view's scale reads (`ShipView.render`: both sides and
    the top); a sail's control points may reach under the sea line past the frame heeled 0.3 rad,
    the schooners' ringtail's by 0.57 m, which reads nothing. Old beside new, each file with its
    profile taken away: `FRAME_MOVED_OLD_M`."""
    ship = make_ship(path)
    roles = ship.sails[BOOM_SAIL[path]].roles
    carries_ringtail = (
        "ringtail" in ship.sails and ship.spars["ringtail_boom"].parent == roles["boom"]
    )
    sheets = (18.0, 45.0, 85.0)
    states = {
        f"{tack}-{sheet}-{ringtail}": on_her_boom(path, tack, sheet, ringtail)
        for tack in ("starboard", "larboard")
        for sheet in sheets
        for ringtail in ((False, True) if carries_ringtail else (False,))
    }
    ids = [roles["gaff"], roles["boom"], BOOM_SAIL[path], "ringtail_boom", "ringtail"]
    body = f"""
        const ids = {json.dumps(ids)};
        const mine = g => ids.includes(g.id) || ids.includes(g.of);
        const out = {{}};
        Object.keys(d).forEach(k => {{
          const sk = P.buildSkeleton(d[k].graph, d[k].snap);
          out[k] = [0, 45, 90, 135, 225].map(deg => {{
            const f = deg * Math.PI / 180;
            return {json.dumps(HEELS)}.map(h => {{
              const proj = P.makeProjector(f, h);
              const fr = sk.frame.map(proj);
              const xs = fr.map(p => p.x), ys = fr.map(p => p.y);
              const box = {{minX: Math.min(...xs), maxX: Math.max(...xs),
                            minY: Math.min(...ys), maxY: Math.max(...ys)}};
              let over = -1e9, n = 0;
              sk.figures.filter(mine).forEach(g => {{
                (g.path ? P.flattenPath(g.path) : g.pts).map(proj).forEach(q => {{
                  over = Math.max(over, box.minX - q.x, q.x - box.maxX, box.minY - q.y,
                                  q.y - box.maxY);
                  n += 1;
                }});
              }});
              return {{frame: box, over: over, n: n, bounds: P.project(sk, f, h).bounds}};
            }});
          }});
        }});
        return out;
    """
    got = run_js(tmp_path, states, body)
    first = got[next(iter(got))]
    tol = FRAME_STILL_MOVES_M.get(path, 1e-6)
    past = RINGTAIL_PAST_THE_FRAME_M.get(path, 1e-6)
    for name, views in got.items():
        for by_heel, same_by_heel in zip(views, first, strict=True):
            for heel, view, same in zip(HEELS, by_heel, same_by_heel, strict=True):
                assert view["n"] > 10 and view["over"] <= past, (name, heel, view["over"])
                for k in ("minX", "maxX", "minY", "maxY"):
                    assert view["frame"][k] == pytest.approx(same["frame"][k], abs=tol), (name, k)
                for k in ("minX", "maxX", "minY"):
                    bound = pytest.approx(same["bounds"][k], abs=max(tol, past))
                    assert view["bounds"][k] == bound, (name, k)
    # old: the same states with no profile, the four directions alone
    bare = {
        k: without_profile(on_her_boom(path, *k.split("-")[:1], float(k.split("-")[1])))
        for k in (f"{tack}-{sheet}" for tack in ("starboard", "larboard") for sheet in sheets)
    }
    old = run_js(
        tmp_path,
        bare,
        """
        const boxes = {};
        Object.keys(d).forEach(k => {
          const sk = P.buildSkeleton(d[k].graph, d[k].snap);
          [0, 45, 90, 135, 225].forEach(deg => [0, 0.17].forEach(h => {
            (boxes[deg + ' ' + h] = boxes[deg + ' ' + h] || [])
              .push(P.project(sk, deg * Math.PI / 180, h).bounds);
          }));
        });
        let spread = 0;
        Object.keys(boxes).forEach(key => ['minX', 'maxX', 'minY', 'maxY'].forEach(k => {
          const vs = boxes[key].map(b => b[k]);
          spread = Math.max(spread, Math.max(...vs) - Math.min(...vs));
        }));
        return spread;
        """,
    )
    assert old == pytest.approx(FRAME_MOVED_OLD_M[path], abs=0.01)


@needs_node
@pytest.mark.parametrize("sheet_deg", [18.0, 45.0, 85.0])
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
@pytest.mark.parametrize("path", list(BOOM_SAIL))
def test_her_boom_sails_sheet_leads_from_its_boom_to_her_own_taffrail(
    tmp_path, path, tack, sheet_deg
):
    """On a hull drawn from her profile a boom sail's sheet runs from the boom's end to the taffrail
    on the centreline, as the driver's does (Ext §17.6). Old, to the side 2 m abaft the clew: on
    the razee, whose boom overhangs her taffrail by 9 m, a lead 11 m abaft her stern at her deck's
    datum, in the air; on the eight 3.3 to 6.8 m abaft theirs (`SHEET_END_X_M`). A hull with no
    profile keeps that lead."""
    data = on_her_boom(path, tack, sheet_deg)
    sail, graph = BOOM_SAIL[path], data["graph"]
    boom_id = next(s for s in graph["sails"] if s["id"] == sail)["roles"]["boom"]
    body = f"""
        const sk = P.buildSkeleton(d.graph, d.snap);
        return {{boomEnd: sk.spars['{boom_id}'].b,
                 sheets: sk.figures.filter(f => f.kind === 'line' && f.cls === 'sheet' &&
                                                f.of === '{sail}').map(f => f.pts)}};
    """
    got = run_js(tmp_path, data, body)
    hull = graph["hull"]
    taffrail = taffrail_of(graph)
    assert got["sheets"] == [[pytest.approx(got["boomEnd"]), pytest.approx(taffrail, abs=1e-9)]]
    old_x, new_x = SHEET_END_X_M[path]
    assert taffrail[0] == pytest.approx(new_x, abs=0.005)
    if path == RAZEE and sheet_deg == 18.0:  # by the wind she carries it out far beyond her stern
        assert got["boomEnd"][0] < taffrail[0] - 5.0
    without_profile(data)
    bare = run_js(tmp_path, data, body)
    lee = 1.0 if tack == "larboard" else -1.0
    end = bare["boomEnd"]
    lead = [end[0] - 2.0, lee * hull["beam_m"] / 2.0, hull["deck_height_m"]]
    assert bare["sheets"] == [[pytest.approx(end), pytest.approx(lead)]]
    if tack == "larboard" and sheet_deg == 18.0:
        assert lead[0] == pytest.approx(old_x, abs=0.005)


HEAD_ROOM_M = 6.0 * 0.3048  # the 64's driver boom's (Bel §1.5, §4.6; the lead's note of 2026-10-29)
# Each file's boom from its jaws to her taffrail: its least over her drawn decks and over her rail,
# metres, as it was drawn level at its jaws' height (`BOOM_CLEAR_LEVEL_M`, old) and as it is drawn
# topped up BOOM_STEEVE_DEG, along its line (`BOOM_CLEAR_M`, new; the owner's word of 2026-11-05).
# The eight's are measured at the hull step's landing and recorded, not ruled: no spar moves in it
# (Build-Ships.md §5.6, §5.0 principle 8), and the 64's jaws stand where her file puts them, for
# 6 ft of head room under the level line (HEAD_ROOM_M). Under the rail, a negative: level, the
# frigate's boom ran 0.10 m under her quarterdeck and 1.83 m under her taffrail, the brigs' 0.38 m
# under theirs, the smack's 0.11 m, the schooners' 0.02 m; topped up, the frigate's alone, 1.35 m
# under her taffrail (her file's jaws, a later package's figure), clearing her quarterdeck by
# 0.26 m. A rig's heights against the drawn lines are a later package's, for the owner's eye first.
# The *Neufchatel*'s measured at her landing (package 75, B2), by this case's arithmetic: her main
# boom 1.65 m over her decks and 0.29 m over her rail level, 2.13 and 0.89 m (0.885) along its line.
BOOM_CLEAR_LEVEL_M = {
    SIXTY_FOUR: (HEAD_ROOM_M, 1.16),
    RAZEE: (1.15, 0.01),
    FRIGATE: (-0.10, -1.83),
    BRIG: (1.63, -0.38),
    MERCHANT_BRIG: (1.63, -0.38),
    CUTTER: (1.68, 0.57),
    SMACK: (0.87, -0.11),
    SCHOONER: (1.25, -0.02),
    PRIVATEER: (1.25, -0.02),
    NEUFCHATEL: (1.65, 0.29),
}
BOOM_CLEAR_M = {
    SIXTY_FOUR: (2.41, 1.78),
    RAZEE: (1.28, 0.58),
    FRIGATE: (0.26, -1.35),
    BRIG: (2.12, 0.27),
    MERCHANT_BRIG: (2.12, 0.27),
    CUTTER: (1.70, 0.78),
    SMACK: (0.87, 0.35),
    SCHOONER: (1.58, 0.53),
    PRIVATEER: (1.58, 0.53),
    NEUFCHATEL: (2.13, 0.89),
}


@needs_node
@pytest.mark.parametrize("path", list(BOOM_CLEAR_M))
def test_her_booms_and_her_courses_foot_stand_clear_of_her_drawn_decks(tmp_path, path):
    """The clew check (Bel §1.5) and the lead's rulings of 2026-10-30 as they are drawn, the after
    sail at no sheet, in the fore-and-aft plane. The boom, topped up BOOM_STEEVE_DEG from its jaws,
    stands over her drawn decks and her rail as far aft as she goes, by `BOOM_CLEAR_M` measured
    along its line; the level line from its jaws by `BOOM_CLEAR_LEVEL_M`, as before, for no jaws
    moved. Old beside new: the 64's 2.26 m and 1.59 m to 1.83 m (6 ft, the head room still set by
    it) and 1.16 m; the razee's 1.84 m and 0.70 m to 1.15 m and 0.01 m, literally the least that
    clears her taffrail (at stage A, 0.20 m and 1.33 m under them). Old beside new again, the boom
    topped up (the owner's word of 2026-11-05), level to along its line: the 64's 1.83 and 1.16 m
    to 2.41 and 1.78 m; the razee's 1.15 and 0.01 m to 1.28 and 0.58 m; the frigate's -0.10 and
    -1.83 m to 0.26 and -1.35 m; the brigs' 1.63 and -0.38 m to 2.12 and 0.27 m; the cutter's 1.68
    and 0.57 m to 1.70 and 0.78 m; the smack's 0.87 and -0.11 m to 0.87 and 0.35 m; the schooners'
    1.25 and -0.02 m to 1.58 and 0.53 m. The *Neufchatel*, read here from her landing (package 75,
    B2; no row of hers before it): 1.65 and 0.29 m level, 2.13 and 0.89 m along. The 64's course,
    Steel's words read from the deck its mast stands through, stands 1.84 to 1.14 m over her
    roundhouse deck at its clew, and no lower than 1.6 to 0.9 m with the drawn sag of its foot."""
    ship = make_ship(path)
    for sid in ship.groups["plain sail"]:
        ship.sails[sid].state = SailState.SET
    for sail in ship.sails.values():
        sail.sheet_angle = 0.0
    data = ship_state(ship)
    (boom,) = [s["id"] for s in data["graph"]["spars"] if s["class"] == "boom"]
    got = run_js(
        tmp_path,
        {**data, "boom": boom},
        """
        const sk = P.buildSkeleton(d.graph, d.snap);
        const f = sk.figures.find(x => x.kind === 'sail' && x.id === 'mizzen.course');
        const b = sk.spars[d.boom];
        return {a: b.a, b: b.b,
                course: f ? {corners: f.corners, path: P.flattenPath(f.path)} : null};
        """,
    )
    profile = ship.hull.spec.profile
    jaws, end = got["a"], got["b"]
    assert jaws[1] == 0.0 and end[1] == pytest.approx(0.0, abs=1e-9)
    run = jaws[0] - end[0]
    assert math.degrees(math.atan2(end[2] - jaws[2], run)) == pytest.approx(BOOM_STEEVE_DEG)
    taffrail = profile.rail_m[0][0]
    assert end[0] < taffrail < jaws[0]  # she carries it out beyond her stern
    stations = [taffrail + 0.25 * i for i in range(int((jaws[0] - taffrail) / 0.25) + 1)]

    def along(x: float) -> float:
        """The boom's height over `x`, on its line."""
        return jaws[2] + (jaws[0] - x) * (end[2] - jaws[2]) / run

    for height, (over_deck, over_rail) in (
        (lambda _x: jaws[2], BOOM_CLEAR_LEVEL_M[path]),
        (along, BOOM_CLEAR_M[path]),
    ):
        assert min(height(x) - deck_at(profile, x) for x in stations) >= over_deck - 1e-2
        assert min(height(x) - interp(profile.rail_m, x) for x in stations) >= over_rail - 5e-3
    if got["course"]:
        clew = got["course"]["corners"][2]
        assert clew[2] - deck_at(profile, clew[0]) == pytest.approx(1.14, abs=0.02)
        over = [p[2] - deck_at(profile, p[0]) for p in got["course"]["path"]]
        assert min(over) >= 0.9
    else:
        assert path != SIXTY_FOUR  # the course is hers alone


@needs_node
@pytest.mark.parametrize(
    "state, sheet_deg",
    [
        ("as she starts", 0.0),
        ("furled", 25.0),
        ("in_the_gear", 25.0),
        ("set", 0.0),
        ("set", 18.0),
        ("set", 30.0),
    ],
)
def test_the_razees_spanker_stands_clear_of_the_taffrail_its_boom_clears(
    tmp_path, state, sheet_deg
):
    """The lead's ruling of 2026-10-30 as it is drawn: the boom literally the least that clears her
    taffrail, so its sail must not be drawn through it. Her spanker's foot is laced along its boom,
    with no sag below it, and furled it lies on the boom. Old beside new: the set foot's lowest 6.54
    m above the datum (0.62 m under the boom, by a square sail's sag) and the furled bundle's 6.81 m
    (0.35 m under it), against her taffrail's 7.15 m, to 7.16 m, the boom's. Its head and its leech
    are unmoved, and every other sail: `cutG` is drawn on her mizzen gaff and the *Neufchatel*'s
    main gaff alone among the eleven (`LACED_ON_HER_CUT`)."""
    ship = make_ship(RAZEE)
    if state != "as she starts":
        for sid in ship.groups["plain sail"]:
            ship.sails[sid].state = SailState.SET
        ship.sails["mizzen.spanker"].state = SailState[state.upper()]
        ship.sails["mizzen.spanker"].sheet_angle = math.radians(sheet_deg)
    got = run_js(
        tmp_path,
        ship_state(ship),
        """
        const sk = P.buildSkeleton(d.graph, d.snap);
        const f = sk.figures.find(x => x.kind === 'sail' && x.id === 'mizzen.spanker');
        const b = sk.spars['mizzen.boom'];
        return {state: f.state, boom: b.a[2], path: P.flattenPath(f.path)};
        """,
    )
    assert got["state"] == ("furled" if state == "as she starts" else state)
    assert got["boom"] == pytest.approx(7.16, abs=0.01)
    lowest = min(point[2] for point in got["path"])
    assert lowest >= ship.hull.spec.profile.rail_m[0][1]
    assert lowest == pytest.approx(got["boom"], abs=1e-6)


# The files beside the razee whose gaff sail on a boom files its four corners, so that it is drawn
# on its cut and laced along its boom, with no sag under it and furled on it (`gaffCutOn`): the
# *Neufchatel*'s mainsail, its foot along the boom from the mast as her file has it (package 75,
# B2). Her storm trysail, bent to the same gaff and boom with no corners filed, is drawn on her
# mainsail's corners, since `gaffCutOn` is keyed by the gaff and not the sail: each set alone, the
# two (256 and 130 m2) are drawn to the same extents, as the fixed rule draws the other files'
# storm trysails on the whole of their gaffs and booms (the topsail schooner's 85 m2 as her 198 m2
# mainsail). That is an old mark of the rule, for B5 or the lead, and not a reading. Her fore gaff
# sail is boomless and loose-footed, drawn by the viewer's rule for one (its foot
# `LOOSE_FOOT_HEIGHT_M` over her datum, recorded: Neuf-D §4.4), and is not read here.
LACED_ON_HER_CUT = {NEUFCHATEL}


@needs_node
@pytest.mark.parametrize("path", [p for p in PROFILED if p not in (LUGGER, *PILOT, *LATEEN_DRIVEN)])
def test_every_other_gaff_sail_keeps_the_foot_and_the_bundle_it_was_drawn_with(tmp_path, path):
    """The razee's spanker and the *Neufchatel*'s mainsail alone are drawn laced along their booms
    (`gaffCutOn`, which asks for a profile and four filed corners, and no gaff sail of the other
    eight files them; `LACED_ON_HER_CUT`, hers measured 0 m under her boom set and furled, by the
    same arithmetic). On the seven files with a gaff sail on a boom the set foot still sags under
    the boom (measured 0.50-0.87 m) and the furled bundle hangs under it (0.26-0.33 m), as at
    `af9f13d`, on their own lines as before them: the razee's mend moves no figure of theirs. Each
    is measured under the boom's line, the deepest of the drawn outline below it. Old beside new,
    the boom topped up BOOM_STEEVE_DEG (the owner's word of 2026-11-05), the clew with its end:
    measured under the jaws' height, as the level boom was, 0.50-0.88 m and 0.26-0.33 m; under its
    line, which now rises aft, 0.50-0.87 m and 0.26-0.33 m (under the jaws' height they would now
    read 0.26-0.47 m and 0.03-0.05 m). The bilander carries no gaff sail and no boom (`NO_BOOM`,
    package 75, B4): none is drawn of hers. The 74, as the 64, has no gaff sail: her driver on her
    boom is a lateen cut at the mast (`LATEEN_DRIVEN`, package 75, B7), drawn by the driver's
    cases."""
    bands = {SailState.SET: (0.4, 1.0), SailState.FURLED: (0.2, 0.4)}
    cut = [
        s.id
        for s in make_ship(path).sails.values()
        if s.cls == "gaff" and s.roles.get("boom") and len(s.corners_m or ()) == 4
    ]
    assert bool(cut) == (path in LACED_ON_HER_CUT), cut
    for state, (least, most) in bands.items():
        ship = make_ship(path)
        for sail in ship.sails.values():
            if sail.cls == "gaff":
                sail.state = state
        got = run_js(
            tmp_path,
            ship_state(ship),
            """
            const sk = P.buildSkeleton(d.graph, d.snap);
            return d.graph.sails.filter(s => s.class === 'gaff' && (s.roles || {}).boom).map(s => {
              const f = sk.figures.find(x => x.kind === 'sail' && x.id === s.id);
              const b = sk.spars[s.roles.boom];
              const hx = b.b[0] - b.a[0], hy = b.b[1] - b.a[1], run = Math.hypot(hx, hy);
              const rise = (b.b[2] - b.a[2]) / run;
              // how far each point of the outline lies under the boom's line at its run along it
              return Math.max(...P.flattenPath(f.path).map(p => {
                const at = ((p[0] - b.a[0]) * hx + (p[1] - b.a[1]) * hy) / run;
                return b.a[2] + at * rise - p[2];
              }));
            });
            """,
        )
        assert bool(got) == (path not in NO_BOOM), path  # the bilander's file: none
        for under in got:
            if path in LACED_ON_HER_CUT:
                assert under == pytest.approx(0.0, abs=1e-9), (path, state)
            else:
                assert least <= under <= most, (path, state)


@needs_node
def test_the_razees_spanker_is_drawn_on_its_files_cut(tmp_path):
    """Her gaff sail with its four corners filed, on a hull drawn from her profile: at no sheet its
    tack, throat and peak on the file's, within the rounding, its gaff at the file's peak and its
    head and foot along the gaff and the boom, which it does not fill; its clew on the boom's line
    at the file's foot from the jaws (17.92 m, the run of the filed foot). Old beside new, by the
    fixed rule: the gaff at 35 degrees and the whole of both spars, the peak (-27.10, 24.60) to
    (-25.53, 24.69), the clew's x -36.48 to -34.50, 215 to 191 m2 against the filed 191 (the owner's
    measure, Steel's 202 for a 38: drawn +6.5% to -5.5%, filed -5.4%); on the boom at her taffrail
    (the lead's ruling of 2026-10-30) the clew's x -34.47, the area 200 m2 filed and drawn, -1%.
    Old beside new, the boom topped up BOOM_STEEVE_DEG (the owner's word of 2026-11-05): the clew on
    the file's corner, (-34.47, 7.16), to 0.94 m above it and 0.02 m forward, (-34.45, 8.10); the
    drawn area 200.0 to 195.6 m2 against the filed 200 (-2.2%). The drawing departs from the file
    there, recorded, not hidden; its tack, throat and peak stay the file's."""
    ship = make_ship(RAZEE)
    for sid in ship.groups["plain sail"]:
        ship.sails[sid].state = SailState.SET
    for sail in ship.sails.values():
        sail.sheet_angle = 0.0
    got = run_js(
        tmp_path,
        ship_state(ship),
        """
        const sk = P.buildSkeleton(d.graph, d.snap);
        const f = sk.figures.find(x => x.kind === 'sail' && x.id === 'mizzen.spanker');
        const g = sk.spars['mizzen.gaff'], b = sk.spars['mizzen.boom'];
        return {corners: f.corners, gaff: [g.a, g.b], boom: [b.a, b.b]};
        """,
    )
    spanker = ship.sails["mizzen.spanker"]
    deck = ship.hull.spec.deck_height_m
    tack, throat, peak, clew = [[x, 0.0, z + deck] for x, z in spanker.corners_m]
    drawn_throat, drawn_peak, drawn_clew, drawn_tack = got["corners"]
    for drawn, filed in (
        (drawn_tack, tack),
        (drawn_throat, throat),
        (drawn_peak, peak),
    ):
        assert drawn == pytest.approx(filed, abs=0.03)
    (gaff_a, gaff_b), (boom_a, boom_b) = got["gaff"], got["boom"]
    foot = abs(tack[0] - clew[0])
    assert drawn_clew == pytest.approx(boom_end(boom_a, foot), abs=1e-9)
    assert drawn_clew[2] - clew[2] == pytest.approx(0.94, abs=0.005)  # off the file's corner
    assert drawn_clew[0] - clew[0] == pytest.approx(0.02, abs=0.01)
    drawn = [(p[0], p[2]) for p in got["corners"]]
    area = 0.5 * abs(
        sum(
            x1 * z2 - x2 * z1
            for (x1, z1), (x2, z2) in zip(drawn, drawn[1:] + drawn[:1], strict=True)
        )
    )
    assert spanker.area_m2 == 200.0
    assert area == pytest.approx(195.6, abs=0.1)
    assert math.dist(gaff_a, gaff_b) > math.dist(gaff_a, drawn_peak)
    run, rise = gaff_a[0] - gaff_b[0], gaff_b[2] - gaff_a[2]
    assert math.degrees(math.atan2(rise, run)) == pytest.approx(40.0, abs=0.5)
    assert math.dist(boom_a, boom_b) > math.dist(boom_a, drawn_clew)
    assert drawn_tack == pytest.approx(boom_a)


# The owner's word of 2026-11-05: "the angle of the boom relative to the mast, vertically, on ships
# like the brig and razee. It should probably be a couple of degrees more vertical to properly clear
# the stern of the vessel". Each file's boom where it passes her taffrail's x, its sail set and its
# sheet hauled flat (to the gaff's floor, 18 degrees; the 64's driver bent and set), the wind on her
# larboard quarter: its height over the taffrail (`taffrail_of`), metres, old (level, at its jaws'
# height) beside new (topped up BOOM_STEEVE_DEG). It passes 2.9 to 4.0 m to leeward of her
# centreline there, over her quarter (the *Neufchatel*'s 4.5 m, her main boom 19.57 m from jaws
# 3.17 m above her water-line, against her taffrail's 2.88 m: measured at her landing, B2). The
# 74's, her driver bent and set as the 64's: her boom 3.16 m over her taffrail's crown level, as her
# report gives it, and 3.80 m topped up, 3.8 m to leeward (measured at her step 4, B7).
BOOM_OVER_TAFFRAIL_M = {
    BRIG: (-0.38, 0.31),
    MERCHANT_BRIG: (-0.38, 0.31),
    RAZEE: (0.01, 0.61),
    SCHOONER: (-0.02, 0.66),
    PRIVATEER: (-0.02, 0.66),
    SMACK: (-0.11, 0.38),
    CUTTER: (0.45, 1.05),
    SIXTY_FOUR: (1.16, 1.81),
    FRIGATE: (-1.83, -1.33),
    NEUFCHATEL: (0.29, 1.05),
    SEVENTY_FOUR: (3.16, 3.80),
    DIANA: (0.20, 0.58),
}
# The frigate-36's boom still stands under her taffrail, topped up: her file hangs its jaws 2.4 m
# over her datum, 4.20 m above her water-line against her taffrail's 6.03 m, a file figure for a
# later package (the tuning notes, "Where the existing rig no longer sits right on the new hull",
# her row 3), which the drawing does not hide.
UNDER_HER_TAFFRAIL = {FRIGATE: "her file's boom's jaws, height_m 2.4: a later package's figure"}


@needs_node
@pytest.mark.parametrize("path", PROFILED)
def test_every_boom_on_a_drawn_hull_is_topped_up_to_clear_her_taffrail(tmp_path, path):
    """The owner's word of 2026-11-05, a drawing rule: on a hull drawn from her profile every boom
    stands BOOM_STEEVE_DEG above the level from its jaws, swung by its sheet, its figure drawn
    so, its length the file's; no file moves and the physics reads none of it. Where it passes her
    taffrail, its sail set and its sheet hauled flat, it clears her taffrail by
    `BOOM_OVER_TAFFRAIL_M` on the brigs, the razee, the schooners, the smack, the cutter, the 64,
    the *Neufchatel* and the 74, within 2 cm; drawn level it stood at its jaws' height there, the
    old figure. The frigate-36's still stands under hers, her file's figure
    (`UNDER_HER_TAFFRAIL`). The lugger and the bilander carry no boom (`NO_BOOM`). The same state
    with no profile lays every boom level, as before."""
    sail = DRIVER if path in LATEEN_DRIVEN else BOOM_SAIL.get(path)
    ship = driver_ship(path, bent=True) if path in LATEEN_DRIVEN else make_ship(path)
    for sid in ship.groups["plain sail"]:
        if ship.sails[sid].state is not SailState.UNBENT:
            ship.sails[sid].state = SailState.SET
    if sail:
        ship.sails[sail].state = SailState.SET
        assert math.degrees(set_sheet_angle(ship, ship.sails[sail], 0.0)) == pytest.approx(18.0)
    data = ship_state(ship, awa=math.radians(-150.0), tack="larboard")
    booms = {s["id"]: s for s in data["graph"]["spars"] if s["class"] == "boom"}
    if not sail:
        assert path in NO_BOOM and not booms
        return
    assert path not in NO_BOOM
    bare = without_profile(json.loads(json.dumps(data)))
    got = run_js(
        tmp_path,
        {"drawn": data, "bare": bare, "booms": list(booms)},
        """
        const each = g => {
          const sk = P.buildSkeleton(g.graph, g.snap);
          const out = {};
          d.booms.forEach(id => {
            out[id] = {a: sk.spars[id].a, b: sk.spars[id].b,
                       figures: sk.figures.filter(f => f.kind === 'spar' && f.id === id)
                         .map(f => f.pts)};
          });
          return out;
        };
        return {drawn: each(d.drawn), bare: each(d.bare)};
        """,
    )
    for bid, spec in booms.items():
        a, b = got["drawn"][bid]["a"], got["drawn"][bid]["b"]
        run = math.hypot(b[0] - a[0], b[1] - a[1])
        assert math.degrees(math.atan2(b[2] - a[2], run)) == pytest.approx(BOOM_STEEVE_DEG), bid
        assert math.dist(a, b) == pytest.approx(spec["length_m"]), bid
        assert got["drawn"][bid]["figures"] == [[pytest.approx(a), pytest.approx(b)]], bid
        bare_a, bare_b = got["bare"][bid]["a"], got["bare"][bid]["b"]
        assert bare_b[2] == pytest.approx(bare_a[2], abs=1e-12), bid  # level, with no profile
        assert bare_a[2] == pytest.approx(a[2], abs=1e-12), bid  # from the same jaws' height
        assert math.dist(bare_a, bare_b) == pytest.approx(spec["length_m"]), bid
    boom = next(s for s in data["graph"]["sails"] if s["id"] == sail)["roles"]["boom"]
    a, b = got["drawn"][boom]["a"], got["drawn"][boom]["b"]
    taffrail = taffrail_of(data["graph"])
    t = (taffrail[0] - a[0]) / (b[0] - a[0])
    assert 0.0 < t < 1.0  # it passes over her stern
    over = a[2] + t * (b[2] - a[2]) - taffrail[2]
    old, new = BOOM_OVER_TAFFRAIL_M[path]
    assert a[2] - taffrail[2] == pytest.approx(old, abs=0.02)  # level, at its jaws' height
    assert over == pytest.approx(new, abs=0.02)
    if path in UNDER_HER_TAFFRAIL:
        assert over < 0.0, UNDER_HER_TAFFRAIL[path]
    else:
        assert over > 0.0, path


# The least the storm mizzen's foot stands over the deck under it, metres: over 0.1 on the 64 and
# the razee, and the frigate's 0.041, measured at no sheet at its clew, where her quarterdeck rises
STORM_MIZZEN_CLEAR_M = {SIXTY_FOUR: 0.1, RAZEE: 0.1, FRIGATE: 0.04}


@needs_node
@pytest.mark.parametrize("path", list(STORM_MIZZEN_CLEAR_M))
@pytest.mark.parametrize("sheet_deg", [0.0, 25.0])
def test_her_storm_mizzens_foot_stands_clear_of_her_drawn_deck(tmp_path, path, sheet_deg):
    """The clew check's reason on her storm mizzen (old, the 64's foot 0.05-0.91 m under her
    roundhouse deck, the razee's 0.93-0.95 m): cut from the quarterdeck, its foot ran through the
    deck she carries over it. Its tack stands at her rail over the foot's run, and drawn, at no
    sheet and sheeted, the foot from tack to clew stands over the deck under it: every file that
    carries a storm mizzen, the rest a storm trysail on the boom."""
    ship = make_ship(path)
    after = "mizzen.course" if "mizzen.course" in ship.sails else "mizzen.spanker"
    ship.sails[after].state = SailState.UNBENT
    storm = ship.sails["storm_mizzen"]
    storm.state = SailState.SET
    storm.sheet_angle = math.radians(sheet_deg)
    got = run_js(
        tmp_path,
        ship_state(ship),
        """
        const sk = P.buildSkeleton(d.graph, d.snap);
        const f = sk.figures.find(x => x.kind === 'sail' && x.id === 'storm_mizzen');
        return {corners: f.corners};
        """,
    )
    profile = ship.hull.spec.profile
    tack, clew = got["corners"][0], got["corners"][-1]
    if tack[2] > clew[2] + 1.0:  # the corners run from the peak: take the foot's two ends
        tack = got["corners"][1]
    assert abs(tack[2] - clew[2]) < 1e-6
    for t in [i / 8.0 for i in range(9)]:
        x = tack[0] + t * (clew[0] - tack[0])
        assert tack[2] - deck_at(profile, x) > STORM_MIZZEN_CLEAR_M[path], x


@needs_node
@pytest.mark.parametrize("facing_deg", [150.0, 180.0, 210.0, 0.0, 30.0, 330.0])
@pytest.mark.parametrize("rig", MIZEN_RIGS)
def test_the_mizen_yards_after_part_stands_on_its_own_side_of_the_mizzen_topsail(
    tmp_path, facing_deg, rig
):
    """The mizen yard is cut at its truss into two pieces, each sorted at its own middle. Its after
    part stands up to 8.3 m abaft the mizzen topsail: seen from aft it is drawn over that sail,
    with the course it carries behind it; seen from forward, behind it. As one figure, sorted at
    the yard's middle, the topsail hid it from astern and it crossed the topsail from the bow."""
    facing = math.radians(facing_deg)
    body = f"""
        const sk = P.buildSkeleton(d.graph, d.snap);
        return P.project(sk, {facing}, 0).figures.map(f => [f.id, f.kind, f.piece || null]);
    """
    data = mizen_by_the_wind("larboard", 30.0, rig=rig)
    ids = [tuple(fig) for fig in run_js(tmp_path, data, body)]
    after = ids.index(("mizzen.yard", "spar", None))
    fore = ids.index(("mizzen.yard", "spar", "fore"))
    topsail = ids.index(("mizzen.topsail", "sail", None))
    course = ids.index((MIZEN_COURSE, "sail", None))
    assert after != fore
    if abs(facing_deg - 180.0) <= 90.0:  # seen from aft: the farther drawn first
        assert topsail < after and topsail < course
    else:
        assert after < topsail and course < topsail
    assert sum(1 for i in ids if i[0] == "mizzen.yard") == 2


@needs_node
@pytest.mark.parametrize("sail", [MIZEN_COURSE, DRIVER])
@pytest.mark.parametrize("sheet_deg", [0.0, 30.0, 60.0])
def test_a_luff_laced_to_the_mast_lies_on_the_mast(tmp_path, sail, sheet_deg):
    """On her file the course and the driver are laced to the mast, so the drawn luff stays on it
    however the sail is sheeted: it bellied as a leech does, standing 1.02 m off the mast (the
    course) and 0.93 m (the driver) at a sheet of 30 degrees."""
    data = driver_by_the_wind("larboard", sheet_deg, bent=sail == DRIVER, rig=SIXTY_FOUR)
    body = f"""
        const sk = P.buildSkeleton(d.graph, d.snap);
        const m = sk.spars['mizzen.mast'];
        const f = sk.figures.find(x => x.kind === 'sail' && x.id === '{sail}');
        const pts = P.flattenPath(f.path);
        return pts.slice(-3).map(p => Math.hypot(p[0] - m.xAt(p[2]), p[1]));
    """
    assert max(run_js(tmp_path, data, body)) < 0.01


@needs_node
@pytest.mark.parametrize("path", PROFILED)
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_her_headsails_sheets_lead_to_her_drawn_side_abaft_the_fore_mast(tmp_path, path, tack):
    """Every jib-headed sail forward of her foremost mast has its sheet from its clew aft to her
    drawn rail a metre abaft that mast, as the spritsail's (old, her drawn side at the datum, 0.69
    to 2.50 m under the rail). The rule a hull with no profile keeps, two metres abaft the clew and
    half the beam out, stops abreast the knee of the head on the 64's hull (the jib's, at x 29.10
    m, y 6.77 m), in the air where she has no breadth."""
    ship = make_ship(path)
    for sid in ship.groups["plain sail"]:
        ship.sails[sid].state = SailState.SET
    fore_x = max(s.x_m for s in ship.spars.values() if s.cls == "mast")
    heads = {
        s.id
        for s in ship.sails.values()
        if s.cls == "jibheaded" and s.x_m > fore_x and s.state is not SailState.UNBENT
    }
    assert bool(heads) == (path not in NO_HEAD_SAIL), path
    if not heads:
        return
    for sid in heads:
        ship.sails[sid].state = SailState.SET
    awa = math.radians(60.0) * (1.0 if tack == "starboard" else -1.0)
    data = ship_state(ship, awa=awa, tack=tack)
    got = run_js(
        tmp_path,
        data,
        """
        const sk = P.buildSkeleton(d.graph, d.snap);
        const of = {};
        sk.figures.filter(f => f.kind === 'sail').forEach(f => { of[f.id] = f.corners; });
        const masts = d.graph.spars.filter(s => s.class === 'mast').map(s => sk.spars[s.id].x);
        return {foreX: Math.max(...masts), of: of, lines: sk.figures
          .filter(f => f.kind === 'line' && f.cls === 'sheet').map(f => [f.of, f.pts])};
        """,
    )
    hull = data["graph"]["hull"]
    x = got["foreX"] - 1.0
    _, out, rail = rail_end(hull, x, 1.0)
    assert 0.0 < out < hull["beam_m"] / 2.0
    assert rail > hull["deck_height_m"]
    head = [ln for ln in got["lines"] if ln[0] in heads]
    assert {ln[0] for ln in head} == heads
    for sid, (clew, lead) in head:
        assert clew == pytest.approx(got["of"][sid][2]), sid
        assert lead[0] == pytest.approx(x), sid
        assert abs(lead[1]) == pytest.approx(out, abs=1e-3), sid
        assert lead[2] == pytest.approx(rail, abs=1e-3), sid


@needs_node
@pytest.mark.parametrize("rig", MIZEN_RIGS)
@pytest.mark.parametrize("facing_deg", [0.0, 45.0, 90.0, 135.0, 225.0])
def test_the_frame_holds_the_drivers_boom_beyond_the_taffrail_across_states(
    tmp_path, facing_deg, rig
):
    """Ext §17.6: `fullRigFrame` holds the boom's swing, which reaches far beyond the taffrail,
    every way about its jaws (with the four directions alone the boom sheeted 45 degrees moved
    the bounds seen on the quarter, measured), and the driver's peak on its driver yard about
    the yard's truss, so every point of the yard, the boom, the two after sails, the driver yard
    and their lines lies within the frame alone, upright or heeled; and the view's scale is the
    same on either tack, at any sheet, set, in the gear or furled, with the driver bent or in
    the sail room, its boom rigged in and not drawn (Ext §17.11). The frame reaches aft to the
    boom's end, beyond the taffrail."""
    states = {
        f"{tack}-{sheet}-{state.value}-{'driver' if bent else 'course'}": driver_by_the_wind(
            tack, sheet, state, bent, rig
        )
        for tack in ("starboard", "larboard")
        for sheet in (18.0, 45.0, 85.0)
        for state in (SailState.SET, SailState.IN_THE_GEAR, SailState.FURLED)
        for bent in (True, False)
    }
    body = f"""
        const f = {math.radians(facing_deg)};
        const ids = ['mizzen.yard', 'mizzen.boom', 'mizzen.course', 'mizzen.driver'];
        const mine = g => ids.includes(g.id) || ids.includes(g.of);
        const out = {{}};
        Object.keys(d).forEach(k => {{
          const sk = P.buildSkeleton(d[k].graph, d[k].snap);
          const views = {json.dumps(HEELS)}.map(h => {{
            const proj = P.makeProjector(f, h);
            const fr = sk.frame.map(proj);
            const xs = fr.map(p => p.x), ys = fr.map(p => p.y);
            const box = {{minX: Math.min(...xs), maxX: Math.max(...xs),
                          minY: Math.min(...ys), maxY: Math.max(...ys)}};
            let over = -1e9, n = 0;
            sk.figures.filter(mine).forEach(g => {{
              (g.path ? P.flattenPath(g.path) : g.pts).map(proj).forEach(q => {{
                over = Math.max(over, box.minX - q.x, q.x - box.maxX, box.minY - q.y,
                                q.y - box.maxY);
                n += 1;
              }});
            }});
            return {{frame: box, over: over, n: n, bounds: P.project(sk, f, h).bounds}};
          }});
          const t = sk.spars['mizzen.yard'].truss;
          out[k] = {{views: views, aft: Math.min(...sk.frame.map(p => p[0])),
                     jaws: sk.spars['mizzen.boom'].a, truss: t,
                     reach: sk.frame.map(p => [p[2], Math.hypot(p[0] - t[0], p[1] - t[1])])}};
        }});
        return out;
    """
    got = run_js(tmp_path, states, body)
    graph = next(iter(states.values()))["graph"]
    file, boom, _deck = _driver_file(graph)
    taffrail_x = taffrail_of(graph)[0]
    first = got[next(iter(got))]["views"]
    for name, drawn in got.items():
        assert drawn["aft"] <= drawn["jaws"][0] - boom["length_m"] + 1e-9 < taffrail_x, name
        # the yard's own swing reaches the driver's peak, bent or not, as it reaches the
        # course's (B5.2): at the peak's height, as far from the truss as the peak
        head = math.dist(file[2], drawn["truss"])
        at_peak = [r for z, r in drawn["reach"] if abs(z - file[2][2]) < 1e-9]
        assert at_peak and max(at_peak) >= head - 1e-9, name
        for heel, view, same in zip(HEELS, drawn["views"], first, strict=True):
            assert view["n"] > 10 and view["over"] <= 1e-6, (name, heel, view["over"])
            for k in ("minX", "maxX", "minY", "maxY"):
                assert view["frame"][k] == pytest.approx(same["frame"][k], abs=1e-6), (name, k)
                assert view["bounds"][k] == pytest.approx(same["bounds"][k], abs=1e-6), (name, k)


def shifted_for_the_driver_and_back(rig: str) -> dict[str, dict]:
    """Through the engine's own shift (B3.5, `shift_sail`; Ext §17.11), with the course set and
    sheeted: "shift the mizen for the driver" and then "shift the driver for the mizen", run to
    their ends on a bare ship. The graph and snapshot at each change of the two sails' states and
    sheets and of the boom's being rigged out, eleven, in their order: the course set, brailed,
    both unbent; the boom out; the driver furled, set, brailed, both unbent; the boom in; the
    course furled, set. (Nine before the boom went with the driver, Ext §17.11.)"""
    ship = driver_ship(rig, bent=False)
    runner = Runner(ship)
    awa = math.radians(-30.0)  # on the larboard bow, as test_driver.py's bare ship
    ship.dyn.apparent_wind_angle, ship.dyn.apparent_wind_speed = awa, 6.0
    light_airs = Wind(WindParams.from_nautical(0.0, 3.0, 0.0, 0.0), random.Random(0))
    course, driver = ship.sails[MIZEN_COURSE], ship.sails[DRIVER]
    boom = ship.spars[DRIVER_BOOM]
    course.state = SailState.SET
    set_sheet_angle(ship, course, math.radians(30.0))
    states: dict[str, dict] = {}
    seen: list[tuple] = []

    def draw_if_changed() -> None:
        key = (
            course.state.value,
            driver.state.value,
            boom.rigged_out,
            course.sheet_angle,
            driver.sheet_angle,
        )
        if not seen or key != seen[-1]:
            seen.append(key)
            states[f"{len(states)} {key[:3]}"] = ship_state(ship, awa=awa, tack="larboard")

    draw_if_changed()
    for text in ("shift the mizen for the driver", "shift the driver for the mizen"):
        orders.handle(ship, text)
        for _tick in range(3000):
            if not runner.in_progress():
                break
            runner.step(ship, 1.0, light_airs)
            ship.drain_notes()
            draw_if_changed()
        assert not runner.in_progress(), text
    assert course.state is SailState.SET and driver.state is SailState.UNBENT
    assert boom.rigged_out is False
    assert len(states) == 11, list(states)
    return states


@needs_node
@pytest.mark.parametrize("rig", MIZEN_RIGS)
def test_the_yard_stays_on_the_courses_line_as_the_mizen_is_shifted_for_the_driver_and_back(
    tmp_path, rig
):
    """Ext §17.6, through the engine's own shift (`shifted_for_the_driver_and_back`). Throughout,
    the yard is slung at the same truss, and its heel and peak lie as far from the mast and as high
    along it as with the course set: it swings with the sheet of the sail bent on it and never runs
    out to the driver's peak. Only a bent sail is drawn, never both. The boom (Ext §17.11, old
    beside new): old, drawn in all nine states, amidships until the driver is bent; new, drawn only
    while it is rigged out, from its own phase before the bend to its own phase after the unbend,
    amidships until the driver is bent, and after by the driver's sheet (on a bare ship the shift
    leaves it at no angle); placed there in every state, topped up BOOM_STEEVE_DEG from its jaws.
    Old beside new, the boom topped up (the owner's word of 2026-11-05): its end level with its
    jaws in every state, to 1.04 m above them in every state, its run aft 19.91 m to 19.88 m on the
    fixture and 19.90 m to 19.87 m on the 64."""
    states = shifted_for_the_driver_and_back(rig)
    got = run_js(tmp_path, states, DRIVER_STATES)
    graph = next(iter(states.values()))["graph"]
    origin, axis = _mast_line(graph)
    _file, boom, _deck = _driver_file(graph)

    def place(p: list) -> tuple[float, float]:
        """How far from the mast's line, and how far along it: what a swing about it keeps."""
        along = sum((a - o) * c for a, o, c in zip(p, origin, axis, strict=True))
        return math.hypot(*_off_the_line(p, origin, axis)), along

    first = got[next(iter(got))]
    seen_bent = set()
    for name, drawn in got.items():
        sails = {s["id"]: s for s in states[name]["snap"]["sails"]}
        bent = {sid for sid in (MIZEN_COURSE, DRIVER) if sails[sid]["state"] != "unbent"}
        shown = {sid for sid, k in ((MIZEN_COURSE, "course"), (DRIVER, "driver")) if drawn[k]}
        assert shown == bent and len(bent) <= 1, name
        seen_bent.add(tuple(sorted(bent)))
        assert drawn["truss"] == pytest.approx(first["truss"], abs=1e-9), name
        for end in ("heel", "peak"):
            assert place(drawn[end]) == pytest.approx(place(first[end]), abs=1e-9), (name, end)
        swing = abs(sails[DRIVER]["sheet_angle"]) if DRIVER in bent else 0.0
        jaws = drawn["jaws"]
        want = boom_end(jaws, boom["length_m"], swing)
        assert drawn["boomEnd"] == pytest.approx(want, abs=1e-9), name
        out = next(s for s in states[name]["snap"]["spars"] if s["id"] == DRIVER_BOOM)
        assert [f["pts"] for f in drawn["boom"]] == (
            [[pytest.approx(jaws), pytest.approx(drawn["boomEnd"])]] if out["rigged_out"] else []
        ), name
    # the course bent, then neither while the driver is swayed up, then the driver, and back
    assert seen_bent == {(MIZEN_COURSE,), (), (DRIVER,)}
    assert any(d["driver"] and d["driver"]["state"] == "set" for d in got.values())
    # out from the fourth state to the eighth: bare, furled, set, brailed and bare again
    assert [bool(d["boom"]) for d in got.values()] == [False] * 3 + [True] * 5 + [False] * 3


# The view's frame and bounds in each of `d`'s states, at five facings and every heel, and how
# far aft the frame reaches.
SHIFT_FRAMES = f"""
    const out = {{}};
    Object.keys(d).forEach(k => {{
      const sk = P.buildSkeleton(d[k].graph, d[k].snap);
      const views = [];
      [0, Math.PI / 4, Math.PI / 2, 3 * Math.PI / 4, 5 * Math.PI / 4].forEach(f => {{
        {json.dumps(HEELS)}.forEach(h => {{
          const proj = P.makeProjector(f, h);
          const fr = sk.frame.map(proj);
          const xs = fr.map(p => p.x), ys = fr.map(p => p.y);
          views.push({{frame: {{minX: Math.min(...xs), maxX: Math.max(...xs),
                                minY: Math.min(...ys), maxY: Math.max(...ys)}},
                       bounds: P.project(sk, f, h).bounds}});
        }});
      }});
      const b = sk.spars['mizzen.boom'];
      out[k] = {{views: views, aft: Math.min(...sk.frame.map(p => p[0])),
                 boomEnd: b.a[0] - b.spec.length_m}};
    }});
    return out;
"""


def _frames_are_one(got: dict) -> None:
    """Every state's frame and bounds equal the first's, at every facing and heel, and the frame
    reaches aft to the boom's end."""
    first = got[next(iter(got))]["views"]
    for name, drawn in got.items():
        assert drawn["aft"] <= drawn["boomEnd"] + 1e-9, name
        for view, same in zip(drawn["views"], first, strict=True):
            for k in ("minX", "maxX", "minY", "maxY"):
                assert view["frame"][k] == pytest.approx(same["frame"][k], abs=1e-6), (name, k)
                assert view["bounds"][k] == pytest.approx(same["bounds"][k], abs=1e-6), (name, k)


@needs_node
@pytest.mark.parametrize("rig", MIZEN_RIGS)
def test_the_frame_is_equal_across_the_shift_and_back(tmp_path, rig):
    """Ext §17.11: the boom's swing stays in the fixed frame rigged in as rigged out, so the view
    does not rescale at the shift. In all eleven states of the engine's own shift and back, the boom
    drawn in five of them, the frame and the view's bounds are equal at five facings and every heel,
    and the frame reaches aft to the boom's end, beyond the taffrail."""
    states = shifted_for_the_driver_and_back(rig)
    got = run_js(tmp_path, states, SHIFT_FRAMES)
    _frames_are_one(got)
    graph = next(iter(states.values()))["graph"]
    assert got[next(iter(got))]["aft"] < taffrail_of(graph)[0]


@needs_node
@pytest.mark.parametrize("rig", MIZEN_RIGS)
def test_the_driver_as_the_game_serves_it_is_drawn_on_its_boom(tmp_path, rig):
    """The bent rig's world through the game's own doors (`/api/ship`, `/api/state`): the
    graph serves the driver's cut and its boom among its roles, and the state the course
    unbent; the drawing takes them as above. As she starts, the driver furled at no sheet: the
    yard on the course's line in the fore-and-aft plane, the boom amidships, the driver a bundle
    along its head with its driver yard beyond the yard's peak, and no sheet drawn. Set and
    sheeted, the boom and the driver lie to leeward of the tack the state gives, the yard's fore
    part to windward, and the sheet runs from the boom's end to the taffrail."""
    pytest.importorskip("fastapi")
    from own_page import PageClient

    from freesail.ui.server import Driver, create_app

    path = write_ship(frigate_with_driver_doc(bent=True), tmp_path) if rig == FIXTURE else rig
    scenario = Scenario(wind_from_deg=0.0, wind_speed_kn=10.0, ship_heading_deg=60.0)
    world = make_world(7, str(path), scenario)
    if rig != FIXTURE:  # she is filed with the course bent: the shift's end, as the fixture's doc
        world.ship.sails[MIZEN_COURSE].state = SailState.UNBENT
        world.ship.sails[DRIVER].state = SailState.FURLED
        world.ship.spars[DRIVER_BOOM].rigged_out = True  # out with it (Ext §17.11)
    world.tick()  # her tack and her sails' states are read at a tick
    driver = world.ship.sails[DRIVER]
    with PageClient(create_app(Driver(world))) as client:
        start = {"graph": client.get("/api/ship").json(), "snap": client.get("/api/state").json()}
        driver.state = SailState.SET
        set_sheet_angle(world.ship, driver, math.radians(30.0))
        world.tick()
        sheeted = {"graph": client.get("/api/ship").json(), "snap": client.get("/api/state").json()}
    sail = next(s for s in start["graph"]["sails"] if s["id"] == DRIVER)
    assert sail["cut_at_mast"] is True and sail["roles"]["boom"] == DRIVER_BOOM
    assert {s["id"]: s["state"] for s in start["snap"]["sails"]}[MIZEN_COURSE] == "unbent"
    assert start["snap"]["ship"]["tack"] == sheeted["snap"]["ship"]["tack"] == "larboard"
    course, _yard, deck = _course_and_yard(start["graph"])
    course_peak = [course["corners_m"][2][0], 0.0, deck + course["corners_m"][2][1]]

    furled = run_js(tmp_path, start, DRIVER_FIGURES)
    assert furled["driver"]["state"] == "furled" and furled["course"] is None
    assert furled["peak"] == pytest.approx(course_peak, abs=1e-9)
    assert furled["heel"][1] == pytest.approx(0.0) and furled["boomEnd"][1] == pytest.approx(0.0)
    assert len(furled["boom"]) == 1
    throat, peak = furled["driver"]["corners"][:2]
    assert max(_off_the_segment(p, throat, peak) for p in furled["driver"]["path"]) <= 0.35 + 1e-6
    (yard,) = furled["driverYards"]
    assert yard["pts"] == [pytest.approx(furled["peak"]), pytest.approx(peak)]
    assert not [ln for ln in furled["lines"] if ln["cls"] == "sheet"]

    set_ = run_js(tmp_path, sheeted, DRIVER_FIGURES)
    assert set_["driver"]["state"] == "set" and set_["truss"] == pytest.approx(furled["truss"])
    assert set_["heel"][1] < 0.0 < set_["peak"][1]  # on the larboard tack: the peak to starboard
    assert set_["boomEnd"][1] > 0.5 and set_["driver"]["corners"][2][1] > 0.5  # boom and clew
    (sheet,) = [ln["pts"] for ln in set_["lines"] if ln["cls"] == "sheet"]
    assert sheet == [
        pytest.approx(set_["boomEnd"]),
        pytest.approx(taffrail_of(start["graph"]), abs=1e-9),
    ]


@needs_node
def test_the_boom_goes_out_and_comes_in_with_the_driver_through_the_games_own_routes(tmp_path):
    """Ext §17.11 through the game's own doors, on the fixture as the game loads her: `/api/order`
    for the orders, `/api/driver` for the clock, `/api/ship` and `/api/state` for what is drawn. As
    she starts the boom is served rigged in by both, and not drawn. "Shift the mizen for the
    driver": the boom is served out, and drawn amidships, before the driver is bent; then the driver
    on it, furled. "Set the driver": its sheet from the boom's end. "Shift the driver for the
    mizen": the driver down, then the boom served in and gone from the drawing before the course
    goes up. The view's frame and bounds are one through all of it."""
    pytest.importorskip("fastapi")
    from own_page import PageClient

    from freesail.ui.server import Driver, create_app

    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=10.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=240.0,
        ship_speed_kn=4.0,
    )
    world = make_world(7, write_ship(frigate_with_driver_doc(), tmp_path), scenario)
    states: dict[str, dict] = {}
    seen: list[tuple] = []

    with PageClient(create_app(Driver(world))) as client:

        def look() -> None:
            """The two doors the page reads, kept at each change of what they serve of the rig."""
            snap = client.get("/api/state").json()
            sails = {s["id"]: s["state"] for s in snap["sails"]}
            spars = {s["id"]: s["rigged_out"] for s in snap["spars"]}
            key = (sails[MIZEN_COURSE], sails[DRIVER], spars[DRIVER_BOOM])
            if not seen or key != seen[-1]:
                seen.append(key)
                graph = client.get("/api/ship").json()
                states[f"{len(states)} {key}"] = {"graph": graph, "snap": snap}

        def do(text: str, done) -> None:
            """The order by its door, and the clock by its door until `done` of what is served."""
            assert client.post("/api/order", json={"text": text}).json()["kind"] == "order.accepted"
            for _ in range(200):
                tick = client.post("/api/driver", json={"action": "tick", "value": 20})
                assert tick.status_code == 200
                look()
                if done(seen[-1]):
                    return
            raise AssertionError(f"{text}: {seen}")

        client.post("/api/driver", json={"action": "tick", "value": 1})
        look()
        do("shift the mizen for the driver", lambda key: key[1] == "furled")
        do("set the driver", lambda key: key[1] == "set")
        do("shift the driver for the mizen", lambda key: key[0] == "set")

    start = next(iter(states.values()))
    assert seen[0][1:] == ("unbent", False)
    boom_served = next(s for s in start["graph"]["spars"] if s["id"] == DRIVER_BOOM)
    assert boom_served["rigged_out"] is False
    got = run_js(tmp_path, states, DRIVER_STATES)
    # (course, driver, boom out), each in turn as the doors served it, the boom's figure beside it
    drawn = [got[name] for name in states]
    assert [bool(d["boom"]) for d in drawn] == [key[2] for key in seen]
    assert [d["driver"] is not None for d in drawn] == [key[1] != "unbent" for key in seen]
    # out before the driver is bent, and it lies amidships then
    bare_and_out = seen.index(("unbent", "unbent", True))
    (figure,) = drawn[bare_and_out]["boom"]
    assert figure["pts"][1][1] == pytest.approx(0.0)
    assert seen.index(("unbent", "furled", True)) == bare_and_out + 1
    # in after the driver is down, and before the course goes up
    bare_and_in = len(seen) - 1 - seen[::-1].index(("unbent", "unbent", False))
    assert seen[bare_and_in - 1] == ("unbent", "unbent", True)
    assert seen[bare_and_in + 1][0] != "unbent"
    assert drawn[bare_and_in]["boom"] == [] and seen[-1][2] is False
    # set: its sheet from the boom's end; the course back at the end: its own sheet, no boom
    (set_, end) = (drawn[seen.index(("unbent", "set", True))], drawn[-1])
    (sheet,) = [ln["pts"] for ln in set_["lines"] if ln["id"] == f"{DRIVER}.sheet"]
    assert sheet[0] == pytest.approx(set_["boomEnd"])
    assert end["course"]["state"] == "set" and end["boom"] == [] and end["driver"] is None
    assert not [ln for ln in end["lines"] if ln["id"].startswith(DRIVER)]
    _frames_are_one(run_js(tmp_path, states, SHIFT_FRAMES))


# -- the painter's order of a hull drawn from her profile (the hull step's landing) ---------------

SWEEP = """
    const whole = P.buildSkeleton(d.graph, d.snap);
    const hull = whole.figures.filter(f => f.kind === 'hull');
    const sk = d.hullOnly ? {figures: hull, frame: []} : whole;
    const out = [];
    for (let deg = 0; deg < 360; deg += 15) {
      for (const heel of [0, 0.1, -0.1, 0.2, -0.2]) {
        const scene = P.project(sk, deg * Math.PI / 180, heel);
        out.push({deg, heel, figures: scene.figures.map(f => ({
          kind: f.kind, part: f.part || null, cls: f.cls || null, side: f.side || null,
          layer: f.layer || null, depth: f.depth, id: f.id || null, at: f.at,
          faces: f.faces || null}))});
      }
    }
    return out;
"""


def sweep_of(tmp_path, path, *, hull_only=False):
    return run_js(tmp_path, {**ship_state(make_ship(path)), "hullOnly": hull_only}, SWEEP)


def toward(deg: int) -> tuple[float, float]:
    return math.cos(math.radians(deg)), math.sin(math.radians(deg))


@needs_node
def test_a_lug_at_the_stern_stands_before_the_quarter_and_abaft_it_behind(tmp_path):
    """The lugger's mizen lug, her mast at the stern, from ahead: cut at the mast, its fore part
    inboard of her quarter's faces seen from inside is painted after them, in front of her bulwark;
    its after part, abaft her stern and beyond their planes, stays before them."""
    state = ship_state(make_ship(LUGGER))
    views = run_js(tmp_path, {**state, "hullOnly": False}, SWEEP)
    view = next(v for v in views if v["deg"] == 0 and v["heel"] == 0)
    figures = view["figures"]
    pieces = [i for i, f in enumerate(figures) if f["kind"] == "sail" and f["id"] == "mizen.lug"]
    assert len(pieces) == 2
    aft, fore = sorted(pieces, key=lambda i: figures[i]["at"][0])
    assert figures[aft]["at"][0] < -9.45  # abaft her taffrail
    faces = [i for i, f in enumerate(figures) if f["layer"] == 1 and f["faces"]]
    assert faces
    inboard = [i for i in faces if fore > i]
    assert inboard, "the fore part comes after faces seen from inside"

    def beyond(rig, face):
        off = [a - b for a, b in zip(rig["at"], face["at"], strict=True)]
        return sum(a * n for a, n in zip(off, face["faces"], strict=True)) > 0

    behind = [
        i
        for i in faces
        if beyond(figures[aft], figures[i]) and figures[aft]["depth"] > figures[i]["depth"]
    ]
    assert behind and all(aft < i for i in behind)


@needs_node
@pytest.mark.parametrize("path", [SIXTY_FOUR, RAZEE, FRIGATE, BRIG, MERCHANT_BRIG])
def test_what_stands_on_the_head_paints_after_the_plate_it_stands_on(tmp_path, path):
    """Old beside new (the hull step's landing): each shape's side sorted at its own middle and the
    plate's at the plate's, so abaft the beam, and abeam from the high side, the plate covered it:
    the figure hidden 0.87 m2 on the frigate at facing 270, 1.16 on the 64, 1.34 on the razee at
    105. Now it sorts with its plate and paints straight after it, at every facing and heel."""
    word = graph_of(path)["hull"]["profile"]["form"]["head"]
    assert word in ("figure", "scroll")
    seen = 0
    for view in sweep_of(tmp_path, path):
        figures = view["figures"]
        for side in ("starboard", "larboard"):
            on = [
                i
                for i, f in enumerate(figures)
                if f["part"] == "head" and f["side"] == side and f["cls"] != "strip"
            ]
            plate = [i for i in on if figures[i]["cls"] != word]
            shape = [i for i in on if figures[i]["cls"] == word]
            if shape:
                assert plate and max(plate) < min(shape), (view["deg"], view["heel"], side)
                seen += 1
    assert seen > 0


@needs_node
@pytest.mark.parametrize("path", PROFILED)
def test_a_face_seen_from_inside_goes_first_among_the_hull(tmp_path, path):
    """Old beside new (the hull step's landing): a side's strips and the transom's sorted each at
    its middle, so near end on the far side's cut across the deck's far edge in a saw-tooth, 0.14 m2
    on the frigate and 0.18 on the smack at facing 165. She is a closed body: a face seen from
    inside can cover nothing of hers, so it goes before every other figure of the hull, by a margin
    at edge on, the far quarter's gallery with them forward of about 120 degrees off the bow."""
    seen = 0
    for view in sweep_of(tmp_path, path, hull_only=True):
        figures = view["figures"]
        where = (view["deg"], view["heel"])
        layers = [f["layer"] for f in figures]
        inside = [i for i, layer in enumerate(layers) if layer == 1]
        assert inside == list(range(len(inside))), where
        seen += len(inside)
        along, across = toward(view["deg"])
        if abs(across) > 0.3:
            near = "starboard" if across > 0 else "larboard"
            decks = [i for i, f in enumerate(figures) if f["part"] == "deck"]
            far = [
                i
                for i, f in enumerate(figures)
                if f["part"] == "side" and f["side"] not in (near, None) and layers[i] == 1
            ]
            if decks and far:
                assert max(far) < min(decks), where
            if along > -0.5:
                for i, f in enumerate(figures):
                    if f["part"] == "gallery" and f["side"] not in (near, None):
                        assert layers[i] == 1, where
    assert seen > 0


@needs_node
@pytest.mark.parametrize("path", PROFILED)
def test_the_rig_keeps_its_order_but_against_a_face_seen_from_inside(tmp_path, path):
    """The whole picture, for the same layers. The hull but for those faces and the stern keeps the
    depth's order with the rig among it: no spar or sail moves against a deck or the near side. What
    stands in her is painted after a face seen from inside, in front of it (the lugger's mizen lug
    at her stern against her quarter's bulwark). A rig figure beyond that face's plane, outside her,
    lies behind it and stays before it, as the depths have it (the after part of that lug), and that
    alone holds a face back."""

    def beyond(rig, face):
        off = [a - b for a, b in zip(rig["at"], face["at"], strict=True)]
        return sum(a * n for a, n in zip(off, face["faces"], strict=True)) > 0

    for view in sweep_of(tmp_path, path):
        figures = view["figures"]
        where = (view["deg"], view["heel"])
        rest = [f for f in figures if not f["layer"]]
        for a, b in zip(rest, rest[1:], strict=False):
            assert a["depth"] >= b["depth"] - 1e-3, (where, a, b)
        for i, face in enumerate(figures):
            if face["layer"] != 1:
                continue
            before = [f for f in figures[:i] if f["layer"] != 1]
            if before:
                held_by = before[-1]
                assert held_by["kind"] != "hull", (where, face, held_by)
                assert face["faces"] and held_by["depth"] > face["depth"], (where, face, held_by)
                assert beyond(held_by, face), (where, face, held_by)
            if face["faces"]:
                for rig in figures[i + 1 :]:
                    if rig["kind"] != "hull" and rig["depth"] > face["depth"]:
                        assert not beyond(rig, face), (where, face, rig)


@needs_node
@pytest.mark.parametrize("path", TRANSOMED)
def test_the_stern_seen_from_abaft_is_painted_after_the_rest_of_the_hull(tmp_path, path):
    """Old beside new (the hull step's landing): the lower transom strips sorted forward of the
    aftmost side strips, whose polygons then painted over its corners, 1.03 m2 on the frigate dead
    astern upright and 3.42 on the 64 at facing 165. Abaft about 120 degrees off the bow the stern
    goes after every other figure of the hull. From forward of the beam its face is seen from
    inside and goes first; near the beam it stays at its depth, the quarter standing before it."""
    for view in sweep_of(tmp_path, path, hull_only=True):
        figures = view["figures"]
        along, _across = toward(view["deg"])
        where = (view["deg"], view["heel"])
        stern = [i for i, f in enumerate(figures) if f["part"] in ("transom", "light")]
        assert stern, where
        layers = {figures[i]["layer"] for i in stern}
        if along < -0.5:
            assert layers == {2}, where
            others = [i for i, f in enumerate(figures) if i not in set(stern)]
            assert max(others) < min(stern), where
        elif along >= 0.2:
            # the tuck, sorted with the strip above it, has no face of its own
            assert {figures[i]["layer"] for i in stern if figures[i]["cls"] != "strip tuck"} == {1}
        else:
            assert layers == {None}, where


@needs_node
@pytest.mark.parametrize("path", STERN_LAYERED)
def test_the_stern_stays_under_a_rig_figure_abaft_and_nearer(tmp_path, path):
    """A boom's end or a sheet abaft the transom and nearer than all of it stays in front of it, the
    stern's layer going no later than that; so nothing but such a figure comes between. The
    bilander's round stern, its lights its layer (`STERN_LAYERED`), as a transom."""
    for view in sweep_of(tmp_path, path):
        figures = view["figures"]
        stern = [i for i, f in enumerate(figures) if f["layer"] == 2]
        if not stern:
            continue
        where = (view["deg"], view["heel"])
        assert stern == list(range(stern[0], stern[0] + len(stern))), where
        for rig in figures[: stern[0]]:
            if rig["kind"] != "hull" and rig["at"][0] < max(figures[i]["at"][0] for i in stern):
                assert rig["depth"] >= figures[stern[-1]]["depth"], (where, rig)
        after = figures[stern[-1] + 1 :]
        if any(f["kind"] == "hull" for f in after):
            foremost = max(figures[i]["at"][0] for i in stern)
            nearest = figures[stern[-1]]["depth"]
            first = after[0]
            assert first["kind"] != "hull", (where, first)
            assert first["at"][0] < foremost and first["depth"] < nearest, (where, first)


@needs_node
def test_a_hull_with_no_profile_takes_no_layer(tmp_path):
    """Her painter's order is a hull drawn from her profile's: with none, the depths alone, as
    before (a kept save, or a ship landing before her profile)."""
    state = ship_state(make_ship(FRIGATE))
    state["graph"] = without_profile(state["graph"])
    for view in run_js(tmp_path, {**state, "hullOnly": False}, SWEEP):
        assert not any(f["layer"] for f in view["figures"]), (view["deg"], view["heel"])


@needs_node
@pytest.mark.parametrize("path", PROFILED)
def test_a_strip_faces_by_its_part_above_the_water(tmp_path, path):
    """The way a strip of the side faces, for the layers, is its part above the water's, where she
    is seen: the whole ring's is carried by the run's turn under it, and read a near quarter's
    topsides as seen from inside, painting them under a sail at her stern."""
    got = run_js(
        tmp_path,
        ship_state(make_ship(path)),
        """
        const sk = P.buildSkeleton(d.graph, d.snap);
        return sk.figures.filter(f => f.part === 'side' && f.faces).map(f => {
          const up = f.pts.filter(p => p[2] >= 0);
          const sign = f.side === 'starboard' ? 1 : -1;
          return {faces: f.faces, want: P.faceOut(up.length >= 3 ? up : f.pts, sign)};
        });
        """,
    )
    assert got
    for strip in got:
        assert strip["faces"] == pytest.approx(strip["want"])


@needs_node
@pytest.mark.parametrize("path", [FRIGATE, SIXTY_FOUR, RAZEE])
def test_a_bulkhead_is_seen_only_from_its_open_side(tmp_path, path):
    """Old beside new (the hull step's landing): drawn from both sides, a deck's end was painted
    over the deck above it, a dark wedge across the after end of the frigate's forecastle deck from
    forward of the beam, 0.59 m2 at her sailed heel and 1.97 at 0.205 rad, and on the 64 and the
    razee the same. A deck's after end now shows from abaft and its fore end from forward, and the
    frame does not move for it."""
    graph = graph_of(path)
    decks = graph["hull"]["profile"]["decks_m"]
    got = run_js(
        tmp_path,
        ship_state(make_ship(path)),
        """
        const sk = P.buildSkeleton(d.graph, d.snap);
        const hull = P.hullFigures(d.graph.hull).filter(f => f.part === 'bulkhead' && f.deck);
        const seen = deg => P.project({figures: hull, frame: []}, deg * Math.PI / 180, 0.1)
          .figures.length;
        const bounds = deg => {
          const kept = {figures: sk.figures.filter(f => !f.deck), frame: sk.frame};
          return [P.project(sk, deg * Math.PI / 180, 0.1).bounds,
                  P.project(kept, deg * Math.PI / 180, 0.1).bounds];
        };
        return {ends: hull.map(f => [f.deck, f.pts[0][0]]), forward: seen(30), abaft: seen(150),
                frame: bounds(30)};
        """,
    )
    fore_ends = [word for word, x in got["ends"] if x == decks[word][-1][0]]
    aft_ends = [word for word, x in got["ends"] if x == decks[word][0][0]]
    assert fore_ends and aft_ends and len(fore_ends) + len(aft_ends) == len(got["ends"])
    assert got["forward"] == len(fore_ends)
    assert got["abaft"] == len(aft_ends)
    # the bounds are noted before a figure is culled, so the frame holds a face seen neither way
    frame, without = got["frame"]
    assert frame["minX"] <= without["minX"] and frame["maxX"] >= without["maxX"]


@needs_node
def test_the_hovers_words_on_the_head_name_no_strip(tmp_path):
    """Old beside new: the closing strips of the head (class `strip back`) read "the strip back on
    the head" on hover, 16 polygons at facing 135 on the brig. Now they read as the head itself, and
    what stands on it by its own word."""
    state = ship_state(make_ship(BRIG))
    shipview = ROOT / "client" / "shipview.js"
    titles = run_js(
        tmp_path,
        state,
        f"""
        function node(name) {{
          return {{name, children: [], textContent: '',
            get firstChild() {{ return this.children[0]; }},
            setAttribute() {{}}, appendChild(c) {{ this.children.push(c); return c; }},
            removeChild(c) {{ this.children.splice(this.children.indexOf(c), 1); }}}};
        }}
        global.window = {{Projection: P}};
        global.document = {{createElementNS: (_ns, name) => node(name)}};
        new Function(require('fs').readFileSync({json.dumps(str(shipview))}, 'utf8'))();
        const sk = P.buildSkeleton(d.graph, d.snap);
        const svg = node('svg');
        const hover = [];
        for (const deg of [45, 135, 225, 315]) {{
          window.ShipView.render(svg, P.project(sk, deg * Math.PI / 180, 0.1), null);
          const walk = n => n.children.forEach(c => {{
            if (c.name === 'title') hover.push(c.textContent);
            walk(c);
          }});
          walk(svg);
        }}
        return hover;
        """,
    )
    on_the_head = [t for t in titles if "head" in t and t.startswith("hull")]
    assert on_the_head
    assert not [t for t in titles if "strip" in t]
    assert any("the scroll on the head" in t for t in on_the_head)


# ---------------------------------------------------------------------------
# Package 75, the viewer step for the rig's lines (the lead's ruling of 2026-10-31; the rows marked
# V in docs/dev/TuningNotes.md, "Where the existing rig no longer sits right on the new hull"): the
# sheets', the braces' and the tacks' ends read from the drawn rail and the stem head in place of
# the old datum and half the beam. Nothing here moves a file: the old hull's rail stood at the
# datum, so the old ends lay on it, and the hull step raised the rail from under them.
# ---------------------------------------------------------------------------


RAIL_BAND_M = 0.005  # a line's end on the drawn rail, each way
JIB_TACK_FRACTION = 0.04  # projection.js's: a tack this far up its stay from the stay's foot
# The height a head sail's tack comes to on a stay landing on the stem head, m: her stem head's top,
# or the rail's where it stands higher (the brigs' 3.64, the frigate's 4.62, the *Neufchatel*'s
# 2.78 over her stem head's 2.35), 2 cm over it (projection.js's STEM_TACK_CLEAR_M, so that the
# foot's line is not stroked along the rail's).
STEM_TACK_Z_M = {
    FRIGATE: 4.64,
    BRIG: 3.66,
    MERCHANT_BRIG: 3.66,
    CUTTER: 2.83,
    LUGGER: 2.94,
    SMACK: 2.76,
    SCHOONER: 2.69,
    PRIVATEER: 2.69,
    NEUFCHATEL: 2.80,
    BILANDER: 2.67,  # her stem head's 2.65 (package 75, B4)
    DIANA: 5.11,  # her stem head's 5.09, 1.50 m over her rail's end (package 90)
}


def both_sides(*names: str) -> set[str]:
    return {f"{name}.{side}" for name in names for side in ("starboard", "larboard")}


# Each file's lines that come down to her side (the rings V on the close sheets): the braces of the
# yards with no mast abaft them, the sheets of the sails with no yard below them, and the head
# sails' sheets, under all plain sail and every head sail.
LINES_ON_THE_RAIL = {
    FRIGATE: both_sides(
        "mizzen.topsail.yard.brace",
        "mizzen.topgallant.yard.brace",
        "mizzen.crossjack.yard.brace",
        "fore.course.sheet",
        "main.course.sheet",
        "fore.topmast_staysail.sheet",
        "jib.sheet",
        "flying_jib.sheet",
    ),
    SIXTY_FOUR: both_sides(
        "mizzen.topsail.yard.brace",
        "mizzen.topgallant.yard.brace",
        "mizzen.crossjack.yard.brace",
        "fore.course.sheet",
        "main.course.sheet",
        "fore.staysail.sheet",
        "fore.topmast_staysail.sheet",
        "jib.sheet",
    ),
    BRIG: both_sides(
        "main.yard.brace",
        "main.topsail.yard.brace",
        "main.topgallant.yard.brace",
        "fore.course.sheet",
        "main.course.sheet",
        "fore.topmast_staysail.sheet",
        "jib.sheet",
        "flying_jib.sheet",
    ),
    CUTTER: both_sides(
        "square_sail.yard.brace",
        "topsail.yard.brace",
        "topgallant.yard.brace",
        "fore.staysail.sheet",
        "jib.sheet",
    ),
    LUGGER: {"fore.lug.sheet", "main.lug.sheet", "mizen.lug.sheet"}
    | both_sides("jib.sheet", "flying_jib.sheet"),
    SMACK: both_sides(
        "square_sail.yard.brace", "topsail.yard.brace", "fore.staysail.sheet", "jib.sheet"
    ),
    SCHOONER: both_sides(
        "fore.topsail.sheet",
        "fore.sail.sheet",
        "fore.staysail.sheet",
        "jib.sheet",
        "flying_jib.sheet",
    ),
}
LINES_ON_THE_RAIL[RAZEE] = LINES_ON_THE_RAIL[SIXTY_FOUR]
LINES_ON_THE_RAIL[MERCHANT_BRIG] = LINES_ON_THE_RAIL[BRIG]
LINES_ON_THE_RAIL[PRIVATEER] = LINES_ON_THE_RAIL[SCHOONER]
# the 74's as the 64's, her rig the 64's (package 75, B7, measured at her step 4 on both tacks)
LINES_ON_THE_RAIL[SEVENTY_FOUR] = LINES_ON_THE_RAIL[SIXTY_FOUR]
# the *Neufchatel*'s (package 75, B2, measured at her landing): her fore course's sheets as the
# brig's, her fore gaff sail's and her head sails' as the schooners', and the braces of her main's
# two light yards, the brig's main yards' with no mast abaft them
LINES_ON_THE_RAIL[NEUFCHATEL] = both_sides(
    "main.topsail.yard.brace",
    "main.topgallant.yard.brace",
    "fore.course.sheet",
    "fore.sail.sheet",
    "fore.staysail.sheet",
    "jib.sheet",
    "flying_jib.sheet",
)
# the bilander's (package 75, B4, measured at her landing): her fore course's and her head sails'
# sheets as the brig's, and the braces of her main's three yards, the dry yard among them, with no
# mast abaft them; her settee's one sheet to its block (`SHEETED_TO_A_BLOCK`)
LINES_ON_THE_RAIL[BILANDER] = both_sides(
    "main.crossjack.yard.brace",
    "main.topsail.yard.brace",
    "main.topgallant.yard.brace",
    "fore.course.sheet",
    "fore.topmast_staysail.sheet",
    "jib.sheet",
)
LINES_ON_THE_RAIL[DIANA] = LINES_ON_THE_RAIL[FRIGATE]
# the *Concepción*'s as the 74's, her rig the 74's x 1.15 (package 90; old: no row). Measured at her
# landing, her mizzen yards' six braces ended on her own mizzen mast, 24.1 to 27.3 m up: her masts
# stand upright (Pages §5.7), so `mastAftOf` found her mizzen 0.5 m and more abaft her mizzen
# yards. Since the viewer's mend (nudge 103), a brace never led to its own yard's mast, they come
# to her rail as the 74's.
LINES_ON_THE_RAIL[CONCEPCION] = LINES_ON_THE_RAIL[SEVENTY_FOUR]
# a ship's boat, drawn from her own profile since package 82: her lug's one sheet, to her gunwale
LINES_ON_THE_RAIL.update({boat: {"lug.sheet"} for boat in BOATS})
# package 90, the tartane (measured on her files, 2026-11-20; again 2026-11-28 with V2's mend): her
# jib's sheets, her two whole lateens' one sheet each, and her topsail's sheets, her tréou furled
# on deck with its yard in plain sail, so that no yard stands under her topsail (decision 9). Old,
# before V2: her topsail's sheets to the tréou's yard's arms, the yard on deck read as standing
LINES_ON_THE_RAIL.update(
    {
        tartane: both_sides("jib.sheet")
        | both_sides("main.topsail.sheet")
        | {"main.lateen.sheet", "mizzen.lateen.sheet"}
        for tartane in TARTANES
    }
)
# package 90, the xebec (measured on her files, 2026-12-10, on both tacks): her three whole
# lateens' one sheet each, hauled aft and to leeward (Lescallier p. 379), the mizen's to her
# platform's end; she has no head sail and no braced yard
LINES_ON_THE_RAIL.update(
    {xebec: {"fore.lateen.sheet", "main.lateen.sheet", "mizzen.lateen.sheet"} for xebec in XEBECS}
)
# The files with no head sail and no stay to the stem, so that no head sail's sheet leads aft and
# no weather sheet comes across her: the xebec's (package 90), her fore lateen tacked on her beak's
# boomkin in place of a bowsprit and head sails (Design-Ship-Xebec.md §1, row 6), her masts held
# by their column shrouds alone, cast off as each yard is changed round its mast (Lescallier pp.
# 377-378), each lateen's one sheet to leeward (measured on her files, 2026-12-10)
NO_HEAD_SAIL = set(XEBECS)
# package 90, the polacre (measured on her files, 2026-12-10, on both tacks): her two whole
# lateens' one sheet each, the mizen's through the end of her short boom over the transom; her
# three head sails' sheets; her main course's; her mizen topsail's, no square yard under it; and the
# braces of her mizen topsail's yard, no mast abaft it. Her main yards' braces lead to her mizen,
# and her main topsail's sheets to her main yard's arms
LINES_ON_THE_RAIL.update(
    {
        polacre: both_sides(
            "mizzen.topsail.yard.brace",
            "main.course.sheet",
            "mizzen.topsail.sheet",
            "fore.staysail.sheet",
            "jib.sheet",
            "outer_jib.sheet",
        )
        | {"fore.lateen.sheet", "mizzen.lateen.sheet"}
        for polacre in POLACRES
    }
)
# The sails each file hanks to a stay led to the stem, and cuts by the viewer's rule: the 64's and
# the razee's are cut from their files' corners, their tacks on the bowsprit's collar.
STEM_TACKED = {
    FRIGATE: {"fore.storm_staysail"},
    SIXTY_FOUR: set(),
    RAZEE: set(),
    BRIG: {"fore.storm_staysail"},
    MERCHANT_BRIG: {"fore.storm_staysail"},
    CUTTER: {"fore.staysail"},
    # these four's jibs stood here too until the owner's "Definite yes on the jibs" (V-g81,
    # 2027-01-01): each goes out to its own stay at the bowsprit's end (`on_its_own_stay`)
    LUGGER: set(),  # no fore staysail
    SMACK: {"fore.staysail"},
    SCHOONER: {"fore.staysail"},
    PRIVATEER: {"fore.staysail"},
    NEUFCHATEL: {"fore.staysail", "fore.storm_staysail"},  # her storm jib on the jib stay
    BILANDER: {"fore.storm_staysail"},  # her two head sails' stays to the bowsprit and jib-boom
    SEVENTY_FOUR: set(),  # cut from her file's corners, as the 64's (package 75, B7)
    DIANA: {"fore.storm_staysail"},
    CONCEPCION: set(),  # cut from her file's corners, as the 74's (package 90; old: no row)
    # package 90, the tartane: her jib and her storm jib cut from her file's corners, their tacks at
    # the berthelot's end (Design-Ship-Tartane.md §4.3), as the 64's
    TARTANE: set(),
    COASTGUARD_TARTANE: set(),
    # package 90, the xebec: no stay to her stem (`NO_HEAD_SAIL`)
    XEBEC: set(),
    MERCHANT_XEBEC: set(),
    # package 90, the polacre: her three head sails and her storm staysail cut from her file's
    # corners, their tacks on her bowsprit as her corners put them, as the 64's
    POLACRE: set(),
    POLACRE_OF_WAR: set(),
}
# A recorded departure (package 75, B2, for the lead): how far a head sail's tack on a stay to the
# stem stands off the top of her side, where it is more than 5 cm. The *Neufchatel*'s stem head,
# where her bowsprit's lower edge crosses her bow, 2.35 m at 16.65 m, stands 0.43 m under her rail's
# fore end (2.78 m at 16.05 m) and 0.60 m forward of it, so that the tack the rule raises to keep
# the foot over her rail, 2.80 m up her fore stay at 16.37 m, stands 0.20 m off the top of her side,
# in the air forward of her rail's end. Her sail plan draws the bowsprit over the stem about 10 ft
# above her water; the bowsprit's heel and the stem head's height are Neuf-D §3.7 task 7's, not
# taken.
TACK_OFF_HER_SIDE_M = {NEUFCHATEL: 0.202}
# A recorded departure (package 90, for the lead): how far up a stay to the stem the rule raises a
# head sail's tack, as a fraction of the stay's rise, where it is JIB_TACK_FRACTION or more. The
# *Diana*'s stem head, measured on her plan at (17.30, 5.09) and filed at x 17.31 (Pages §5.4),
# stands 1.50 m over her rail's fore end (3.59 m at 17.30), where every other file's stands within
# 0.14 m of its rail or under it. Her fore stay lands on the rail there (the lower of the two), and
# the least tack that keeps her storm staysail's foot over the drawn side, its stem head's top
# among it, stands 2 cm over that top, 10.6% up the stay (measured at her landing), so that it
# stands 0.53 m abaft her stem head's top, off the top of her side in the air (her row of
# `TACK_OFF_HER_SIDE_M`). Her bowsprit crosses the stem head on her plan; where the stay should
# land on so tall a stem head is the viewer's (the root `min(stem head, rail)`), not taken: the
# same root draws her bowsprit 32.13 degrees steeved, her file's 21.5 (`BOWSPRIT_DRAWN`).
TACK_UP_HER_STAY = {DIANA: 0.106}
TACK_OFF_HER_SIDE_M[DIANA] = 0.526
# The sheets each file leads to a block on her deck (B5.4's rule for a settee's one sheet: Ext §5.9
# with the lead's ruling on the bilander's §17 lead item 4, `settee_block`): the bilander's settee's
# (package 75, B4)
SHEETED_TO_A_BLOCK = {BILANDER: {"main.settee.sheet"}}
# The bilander's settee's block (package 75, B4): her clew stands 2.12 m inside her taffrail, so
# that a fathom abaft it at the sail's floor, x -11.41, is 0.37 m inside the taffrail, over her
# round counter; the block, abreast the clew, 1.21 m off her middle line on her quarterdeck's
# height (2.80 m). Her round stern drawn closed to the middle line put her rail there 0.45 m off
# it and the block 0.76 m outboard, a departure recorded at her landing; with her counter drawn
# to its filed half-breadths (the lead's ruling (11) of 2026-11-09, `form.stern.counter_hb_m`,
# Gwyn's 1.55 m at the taffrail) her rail there is 1.45 m off it and the block 0.24 m inside, as
# every other file's: the departure is gone. The trim's block for her cut (x -11.47, 1.57 m off
# the middle line) stands outboard still, her side there 0.95 m off it at the deck's height
# (0.31 m before), the trim's and not the drawing's.
LINE_ENDS = """
    const sk = P.buildSkeleton(d.graph, d.snap);
    const spars = {};
    Object.keys(sk.spars).forEach(id => {
      const r = sk.spars[id];
      spars[id] = {x: r.x, half: r.half, a: r.a, b: r.b};
    });
    const sails = {};
    sk.figures.filter(f => f.kind === 'sail').forEach(f => {
      const spec = d.graph.sails.find(s => s.id === f.id);
      sails[f.id] = {corners: f.corners, stay: f.stay, cut: !!(spec && spec.corners_m)};
    });
    const comesDown = f => f.kind === 'line' && (f.cls === 'brace' || f.cls === 'sheet');
    return {spars: spars, sails: sails, stays: sk.stays,
            foreX: Math.max(...d.graph.spars.filter(s => s.class === 'mast')
                                            .map(s => sk.spars[s.id].x)),
            lines: sk.figures.filter(comesDown)
                             .map(f => ({id: f.id, cls: f.cls, of: f.of, pts: f.pts}))};
"""


def fully_dressed(path: str, tack: str = "larboard", extra: tuple = ()) -> dict:
    """The file under all her plain sail and every head sail she has bent (a boat, her lug), and
    `extra` by id, her yards braced sharp up on `tack`, the weather arm forward: the graph and
    snapshot."""
    ship = make_ship(path)
    for sid in ship.groups.get("plain sail", list(ship.sails)):
        ship.sails[sid].state = SailState.SET
    masts = [s.x_m for s in ship.spars.values() if s.cls == "mast"]
    for sail in ship.sails.values():
        if sail.cls == "jibheaded" and sail.x_m > max(masts) and sail.state is not SailState.UNBENT:
            sail.state = SailState.SET
    for sid in extra:
        ship.sails[sid].state = SailState.SET
    sign = 1.0 if tack == "starboard" else -1.0
    for spar in ship.spars.values():
        if spar.is_yard:
            spar.brace_angle = sign * spar.brace_limit
    return ship_state(ship, awa=math.radians(60.0) * sign, tack=tack)


def where_it_ends(line: dict, graph: dict, spars: dict, tack: str | None = None) -> str:
    """Where a brace's or a sheet's end stands: on her drawn rail; at the taffrail on the centreline
    (a boom sail's); at a settee's block, on her tack (`settee_block`); up in the rig, on a mast
    abaft its yard (a brace's, 0.3 m to its own side) or on the arm of the yard below (a topsail's
    sheet); or elsewhere: on a hull drawn from her profile, in the air."""
    end = line["pts"][1]
    hull = graph["hull"]
    if hull.get("profile"):
        here = rail_end(hull, end[0], 1.0 if end[1] >= 0 else -1.0)
        if end == pytest.approx(here, abs=RAIL_BAND_M):
            return "rail"
    if end == pytest.approx(taffrail_of(graph), abs=RAIL_BAND_M):
        return "taffrail"
    sail = next((s for s in graph["sails"] if s["id"] == line["of"]), {})
    if tack and line["cls"] == "sheet" and sail.get("settee"):
        if end == pytest.approx(settee_block(graph, tack), abs=1e-6):
            return "block"
    if line["cls"] == "brace" and abs(end[1]) == pytest.approx(0.3, abs=1e-9):
        return "mast"
    for spar in spars.values():
        if spar.get("half") and end in (pytest.approx(spar["a"]), pytest.approx(spar["b"])):
            return "yard"
    return "elsewhere"


def lead_x(line: dict, graph: dict, got: dict, on_a_profile: bool = True) -> float:
    """The x abreast which a line comes down: a brace's, four-fifths of its yard's half abaft the
    slings; a square sail's sheet, its clew's; a lug's a metre abaft it, any other two; and on a
    hull drawn from her profile a head sail's, a metre abaft the fore mast."""
    if line["cls"] == "brace":
        yard = got["spars"][line["of"]]
        return yard["x"] - 0.8 * yard["half"]
    sail = next(s for s in graph["sails"] if s["id"] == line["of"])
    clew_x = line["pts"][0][0]
    if sail["class"] == "square":
        return clew_x
    if sail["class"] == "lug":
        return clew_x - 1.0
    if on_a_profile and sail["class"] == "jibheaded" and sail["x_m"] > got["foreX"]:
        return got["foreX"] - 1.0
    return clew_x - 2.0


def side_of(line: dict) -> float:
    """A line's side by its name; a lug's one sheet, its clew's."""
    if line["id"].endswith(".starboard"):
        return 1.0
    if line["id"].endswith(".larboard"):
        return -1.0
    return 1.0 if line["pts"][0][1] >= 0 else -1.0


def assert_every_end_is_on_the_rail_or_up_in_the_rig(
    got: dict, graph: dict, tack: str | None = None
) -> set[str]:
    places = {ln["id"]: where_it_ends(ln, graph, got["spars"], tack) for ln in got["lines"]}
    in_the_air = [i for i, place in places.items() if place == "elsewhere"]
    assert not in_the_air, in_the_air
    on_the_rail = {i for i, place in places.items() if place == "rail"}
    for line in got["lines"]:
        if line["id"] in on_the_rail:
            want = rail_end(graph["hull"], lead_x(line, graph, got), side_of(line))
            assert line["pts"][1] == pytest.approx(want, abs=RAIL_BAND_M), line["id"]
    return on_the_rail


@needs_node
@pytest.mark.parametrize("path", [*PROFILED, *BOATS])
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_each_line_that_comes_down_ends_on_her_drawn_rail(tmp_path, path, tack):
    """The rings marked V on the close sheets: a brace of a yard with no mast abaft it, the sheet
    of a sail with no yard below it and a head sail's sheet each end on her drawn rail on their own
    side, at the rail's height and half-breadth there, read from the served stations. Old, half the
    beam at the datum, the old hull's rail: up to 4.52 m under the new rail, and on the frigate the
    mizzen yards' braces under her counter, in the air 1.9 to 2.3 m outboard of the rail. Every
    other line stays where it was, up in the rig or at the taffrail, and none ends in the air:
    braces leading to the next mast, topsails' sheets to the yard below, boom sails' to the
    taffrail, a settee's to its block (`SHEETED_TO_A_BLOCK`), inside her rail (the bilander's 0.24
    m inside since her counter is drawn, the lead's ruling (11) of 2026-11-09; 0.76 m outboard
    before it). The set of lines on the rail is each file's, exactly."""
    data = fully_dressed(path, tack)
    got = run_js(tmp_path, data, LINE_ENDS)
    on_the_rail = assert_every_end_is_on_the_rail_or_up_in_the_rig(got, data["graph"], tack)
    assert on_the_rail == LINES_ON_THE_RAIL[path]
    blocks = {
        ln["id"]: ln["pts"][1]
        for ln in got["lines"]
        if where_it_ends(ln, data["graph"], got["spars"], tack) == "block"
    }
    assert set(blocks) == SHEETED_TO_A_BLOCK.get(path, set())
    for lid, end in blocks.items():
        outboard = abs(end[1]) - abs(rail_end(data["graph"]["hull"], end[0], 1.0)[1])
        assert outboard < 0.0, lid


@needs_node
@pytest.mark.parametrize("path", [CUTTER, SMACK])
def test_a_square_sail_with_no_yard_below_sheets_to_the_rail_on_the_small_rigs(tmp_path, path):
    """The same rule on a square sail not in plain sail: the cutter's and the smack's, whose sheets
    come down abreast their clews."""
    data = fully_dressed(path, extra=("square_sail",))
    got = run_js(tmp_path, data, LINE_ENDS)
    on_the_rail = assert_every_end_is_on_the_rail_or_up_in_the_rig(got, data["graph"])
    assert on_the_rail == LINES_ON_THE_RAIL[path] | both_sides("square_sail.sheet")


@needs_node
@pytest.mark.parametrize("path", [FRIGATE, SIXTY_FOUR, RAZEE, BRIG, MERCHANT_BRIG])
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_the_fore_courses_weather_sheet_comes_to_the_stem_head_not_past_it(tmp_path, path, tack):
    """Ring 9 (the brig's 8): braced sharp the fore course's weather clew stands forward of the stem
    head, and its sheet ended abreast it half the beam out, 5.85 m off the frigate's stem in the
    air. It comes to the stem head. Its lee sheet stays on the rail abreast its clew."""
    data = fully_dressed(path, tack)
    hull = data["graph"]["hull"]
    got = run_js(tmp_path, data, LINE_ENDS)
    lines = {ln["id"]: ln["pts"] for ln in got["lines"]}
    hx, hz = hull["profile"]["stem_m"][-1]
    clew, end = lines[f"fore.course.sheet.{tack}"]
    assert clew[0] > hx
    assert end == pytest.approx([hx, 0.0, hz], abs=RAIL_BAND_M)
    lee, sign = ("starboard", 1.0) if tack == "larboard" else ("larboard", -1.0)
    clew, end = lines[f"fore.course.sheet.{lee}"]
    assert clew[0] < hx
    assert end == pytest.approx(rail_end(hull, clew[0], sign), abs=RAIL_BAND_M)


@needs_node
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_the_mizen_lugs_sheet_comes_to_her_taffrail_not_past_it(tmp_path, tack):
    """Ring 2 of the lugger: her mizen lug's clew stands far abaft her stern, no outrigger being
    filed, and its sheet ended a metre abaft that, half the beam out, 4.22 m past her taffrail in
    the air. It comes to the taffrail, where her round stern closes to the middle line."""
    data = fully_dressed(LUGGER, tack)
    got = run_js(tmp_path, data, LINE_ENDS)
    clew, end = next(ln["pts"] for ln in got["lines"] if ln["id"] == "mizen.lug.sheet")
    taffrail = taffrail_of(data["graph"])
    assert clew[0] < taffrail[0]
    assert end == pytest.approx(taffrail, abs=RAIL_BAND_M)


def off_her_side(point: list, rail: list) -> float:
    """How far `point` stands from the top of her side, [x, z] aft to forward, seen abeam."""

    def from_segment(p: tuple, q: tuple) -> float:
        dx, dz = q[0] - p[0], q[1] - p[1]
        along = ((point[0] - p[0]) * dx + (point[2] - p[1]) * dz) / max(dx * dx + dz * dz, 1e-12)
        along = min(max(along, 0.0), 1.0)
        return math.hypot(point[0] - p[0] - along * dx, point[2] - p[1] - along * dz)

    return min(from_segment(p, q) for p, q in zip(rail, rail[1:], strict=False))


def on_its_own_stay(stay):
    """Whether a stay of the foremost lower mast is a jib's, which goes out to the bowsprit's end
    (V-g81), and not the forestay, which comes to the stem head (the lead's ruling of 2026-10-31)
    with the staysail on it. A cutter's and a tartane's jib stays are no second stay of that mast's
    from one head, and keep the landings they had."""
    return stay in ("jib.stay", "outer_jib.stay")


def her_tack(graph, stay):
    """The outermost tack of the head sails hanked to a stay, as her file has it."""
    deck = graph["hull"]["deck_height_m"]
    on = [s["corners_m"][0] for s in graph["sails"] if (s.get("roles") or {}).get("stay") == stay]
    x, z = max(on)
    return [x, 0.0, deck + z]


@needs_node
@pytest.mark.parametrize("path", PROFILED)
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_a_stay_to_the_stem_lands_on_the_stem_head_and_its_sails_foot_stands_over_the_rail(
    tmp_path, path, tack
):
    """The cutter's ring 4, the lugger's 7, the smack's 2, the schooners' 5: a stay led to the stem
    landed at half the file's length and the datum, inside her, so that a head sail's tack was 0.71
    to 1.90 m under the rail and its foot, running level aft, showed over the side to leeward as a
    pale tab. It lands on the stem head, the rail there if that is lower, and the tack comes to the
    stem head with it: on the stay, the least above its foot that keeps the foot over the side, so
    that no part of the foot over her lies under the rail and the tack is on her, within 5 cm of the
    top of her side. At 4% up such a stay, the rule every other stay keeps, it stood 0.53 to 0.79 m
    off her stem head in the air, with no stay drawn below it. The 64's and the razee's are cut from
    their files' corners, and stand where they did. The *Neufchatel*'s stands 0.20 m off her side,
    her stem head under her rail's fore end, a recorded departure (`TACK_OFF_HER_SIDE_M`)."""
    ship = make_ship(path)
    for sid in STEM_TACKED[path]:
        ship.sails[sid].state = SailState.SET
    sign = 1.0 if tack == "starboard" else -1.0
    data = ship_state(ship, awa=math.radians(60.0) * sign, tack=tack)
    graph = data["graph"]
    got = run_js(tmp_path, data, LINE_ENDS)
    profile = graph["hull"]["profile"]
    hx, hz = profile["stem_m"][-1]
    head = [hx, 0.0, min(hz, interp(profile["rail_m"], hx))]
    fore = max((s for s in graph["spars"] if s["class"] == "mast"), key=lambda s: s["x_m"])
    stays = [ln["id"] for ln in graph["lines"] if ln["class"] == "stay" and ln["of"] == fore["id"]]
    assert bool(stays) == (path not in NO_HEAD_SAIL), path
    for stay in stays:
        foot = head
        if path in THROUGH_HER_STEM:  # at its sail's tack, on the spar (package 135, V-g48)
            foot = her_tack(graph, stay)
        elif on_its_own_stay(stay) and len(stays) > 1:
            foot = got["spars"]["bowsprit"]["b"]
        assert got["stays"][stay]["foot"] == pytest.approx(foot, abs=1e-9), stay
    tops = rail_tops(graph["hull"])
    rail = [(t[0], t[1]) for t in tops]
    for sid in STEM_TACKED[path]:
        tack_at, _, clew = got["sails"][sid]["corners"]
        stay = got["stays"][got["sails"][sid]["stay"]]
        up = [p - q for p, q in zip(stay["head"], stay["foot"], strict=True)]
        fraction = (tack_at[2] - head[2]) / up[2]
        if path in TACK_UP_HER_STAY:
            assert fraction == pytest.approx(TACK_UP_HER_STAY[path], abs=0.0005), sid
        else:
            assert 0.0 <= fraction < JIB_TACK_FRACTION, sid
        assert tack_at == pytest.approx([f + fraction * u for f, u in zip(head, up, strict=True)])
        assert tack_at[2] == pytest.approx(STEM_TACK_Z_M[path], abs=0.005), sid
        off = off_her_side(tack_at, rail)
        if path in TACK_OFF_HER_SIDE_M:
            assert off == pytest.approx(TACK_OFF_HER_SIDE_M[path], abs=0.005), sid
        else:
            assert off <= 0.05, sid
        for k in range(41):
            x = tack_at[0] + (clew[0] - tack_at[0]) * k / 40.0
            z = tack_at[2] + (clew[2] - tack_at[2]) * k / 40.0
            if tops[0][0] <= x <= tops[-1][0]:
                assert z > interp(rail, x), (sid, x, z)


@needs_node
@pytest.mark.parametrize("path", PROFILED)
def test_a_level_bowsprit_is_rooted_at_the_rail_at_the_stem_beside_its_sheets_height(
    tmp_path, path
):
    """The lead's words: the three level bowsprits "rooted at the sheet's height". The files give no
    key for a root and none is added, so the rule is the drawn hull's: where the file's end gives no
    rise from the stem head the spar lies level from the rail at the stem, under the stem head's box
    where the rail ends in one. The cutter's 2.81 m comes to 2.44 against her sheet's 2.42, the
    smack's 2.60 to 2.22 against the 2.37 of her post's notch; the lugger's 2.83 stands against her
    sheet's 2.79, where it was, having no box. Each lies level, as they did: their ends' rises are
    their files', a figure the physics reads, for the later package. Every other file's stands from
    the stem head, its rise its own. A level spar on a hull with a head under the rail at the stem,
    a beak, is laid on the head's top (`levelRoot`; the cases after this): its file's end may stand
    at the root, as the tartane's éperon's at her beak's top, where a spar on no head's is under
    it. A boomkin with a middle line of its own in the file (`LAID_ON_HER_HEAD`, the xebecs';
    package 135, V-g48) is neither: it lies along her beak at its sheet's steeve, under the rail at
    the stem, on the beak's tip and 0.10 m over its root (the beak rises 6 degrees and the spar 5).

    A spar that rises carries a jib-boom, or is one piece (`ONE_PIECE_BOWSPRIT`, the polacres'),
    each of her head sails cut from her file's corners and tacked on it, no farther out than its
    drawn end and 0.15 m: a file that forgets its jib-boom, its head sails cut by the viewer's rule
    with no corners, fails, as does a one-piece spar with a tack beyond it (package 90, the lead's
    nudge 182)."""
    graph = graph_of(path)
    got = run_js(tmp_path, {"graph": graph}, SPARS_DRAWN)
    profile, deck = graph["hull"]["profile"], graph["hull"]["deck_height_m"]
    (bowsprit,) = [s for s in graph["spars"] if s["class"] == "bowsprit"]
    heel, tip = got["bowsprit"]
    hx, hz = profile["stem_m"][-1]
    stem_head = min(hz, interp(profile["rail_m"], hx))
    by_her_end = {*LEVEL_ROOT_M, *LAID_ON_HER_HEAD}
    assert (deck + bowsprit["height_m"] <= stem_head) == (path in by_her_end)
    booms = [s for s in graph["spars"] if s["class"] in ("jib_boom", "flying_jib_boom")]
    if path in LAID_ON_HER_HEAD:
        assert not booms
        steeve = math.degrees(math.atan2(tip[2] - heel[2], tip[0] - heel[0]))
        assert steeve == pytest.approx(LAID_ON_HER_HEAD[path][2], abs=0.05)
        assert heel[2] < stem_head
        for x, top in profile["head_top_m"]:
            on = heel[2] + (tip[2] - heel[2]) * (x - heel[0]) / (tip[0] - heel[0])
            assert 0.0 <= on - top < 0.11, x
        return
    if path not in LEVEL_ROOT_M:
        if path in THROUGH_HER_STEM:  # well under it (package 135, V-g48)
            assert THROUGH_HER_STEM[path] < stem_head - 0.5
        else:
            assert heel[2] == pytest.approx(stem_head, abs=0.001)
        assert tip[2] > heel[2]
        # a spar that rises carries a jib-boom, or is one piece with her head sails on it, each cut
        # from her file's corners and tacked no farther out than its drawn end (package 90, the
        # polacre, the lead's nudge 182)
        assert (not booms) == (path in ONE_PIECE_BOWSPRIT)
        if not booms:
            heads = [s for s in graph["sails"] if s["class"] == "jibheaded"]
            assert all(s.get("corners_m") for s in heads)
            tacks = [s["corners_m"][0][0] for s in heads if s["corners_m"][0][0] > hx]
            assert tacks and max(tacks) <= tip[0] + 0.15
        return
    # a level spar carries no boom forward of it (the yards under the bowsprit hang from one that
    # rises; package 90, the xebec, the lead's nudge 178, item 3)
    assert not booms
    root, old_root, sheet = LEVEL_ROOT_M[path]
    assert stem_head == pytest.approx(old_root, abs=0.001)
    assert heel == pytest.approx([hx, 0.0, root], abs=0.001)
    assert tip[2] == pytest.approx(root, abs=0.001)  # level
    head = profile.get("head_m")
    if head:  # a beak: the spar on its top, under the rail at the stem
        assert root == pytest.approx(head[-1][1], abs=0.001)
        assert root < stem_head
    else:
        assert deck + bowsprit["height_m"] < root  # the file's end, under it
    assert abs(root - sheet) <= 0.15


THROUGH_STEM = """
    const sk = P.buildSkeleton(d.graph, d.snap || null);
    const sprit = sk.figures.filter(f => f.kind === 'spar' && f.id === 'bowsprit');
    const fore = sk.spars['fore.mast'];
    const lines = {};
    sk.figures.filter(f => f.kind === 'line' && f.cls === 'stay').forEach(f => {
      lines[f.id] = {pts: f.pts, of: f.of, state: f.state};
    });
    return {sprit: sprit.map(f => f.pts), pieces: sprit.map(f => f.piece || null), lines: lines,
            fore: fore ? [fore.a, fore.b] : null};
"""


def _polacre_filed(change):
    """The polacre's graph with one figure of her bow filed otherwise, in memory."""
    graph = copy.deepcopy(graph_of(POLACRE))
    (sprit,) = [s for s in graph["spars"] if s["class"] == "bowsprit"]
    heads = [s for s in graph["sails"] if s["class"] == "jibheaded" and s["corners_m"][0][0] > 13]
    change(sprit, heads)
    return graph


@needs_node
@pytest.mark.parametrize("path", PROFILED)
def test_a_bowsprit_through_her_stem_carries_her_head_stays(tmp_path, path):
    """Package 135 (the owner's V-g48; carried fault 86): the polacre's bow as her file has it. Her
    bowsprit in two pieces on one line, the inner from her fore mast's fore side through her stem to
    where it clears her beak's top, the outer from there to its end; every head sail's tack on it;
    each head stay drawn from her fore masthead to its sail's tack, and the bobstay from the spar's
    end to her beak's point. Old beside new: the spar from her stem head, 1.5 m over where she has
    it, no stay drawn, and the tacks 0.60 to 0.32 m under the drawn spar.

    Every other ship's bowsprit is one piece, and no stay of hers is drawn, as before."""
    graph = graph_of(path)
    got = run_js(tmp_path, {"graph": graph}, THROUGH_STEM)
    if path not in THROUGH_HER_STEM:
        assert len(got["sprit"]) == 1 and got["pieces"] == [None]
        assert got["lines"] == {}
        return
    assert got["pieces"] == ["heel", None]
    (heel, stem), (from_stem, end) = got["sprit"]
    assert stem == from_stem
    # the outer piece from where she comes clear of her beak's top, just before her stem
    point = graph["hull"]["profile"]["head_m"][-1]
    assert stem[2] == pytest.approx(point[1])
    assert 0.0 < stem[0] - graph["hull"]["profile"]["stem_m"][-1][0] < 0.6
    # one line, and every head sail's tack on it
    slope = (end[2] - stem[2]) / (end[0] - stem[0])
    assert (stem[2] - heel[2]) / (stem[0] - heel[0]) == pytest.approx(slope)
    deck = graph["hull"]["deck_height_m"]
    heads = [
        s for s in graph["sails"] if s["class"] == "jibheaded" and s["corners_m"][0][0] > stem[0]
    ]
    assert len(heads) == 4  # her three head sails and her storm staysail
    for sail in heads:
        x, z = sail["corners_m"][0]
        assert deck + z == pytest.approx(stem[2] + slope * (x - stem[0]), abs=0.01), sail["id"]
    # her heel against her fore mast's fore side, over her deck
    a, b = got["fore"]
    mast_x = a[0] + (b[0] - a[0]) * (heel[2] - a[2]) / (b[2] - a[2])
    assert heel[0] - mast_x == pytest.approx(0.24, abs=0.03)  # half her mast, 0.48 m at the deck
    assert heel[2] > deck + 0.5
    # her head stays at their sails' tacks, and the bobstay to her beak's point
    assert set(got["lines"]) == {"fore.stay", "jib.stay", "outer_jib.stay", "bobstay"}
    for sid in ("fore.stay", "jib.stay", "outer_jib.stay"):
        assert got["lines"][sid]["pts"][0] == pytest.approx(b, abs=0.001)
        assert got["lines"][sid]["pts"][1] == pytest.approx(her_tack(graph, sid)), sid
    assert got["lines"]["bobstay"]["pts"] == [
        pytest.approx(end),
        pytest.approx([point[0], 0.0, point[1]]),
    ]


@needs_node
def test_a_bow_is_read_from_what_is_filed_and_not_from_a_ships_name(tmp_path):
    """The rule that takes a bowsprit through her stem, a condition at a time, on the polacre's
    graph with one figure filed otherwise: a head sail's tack off the line, the spar's end off it,
    one head sail alone, or a line that leaves her stem under half a metre below her stem head; each
    alone gives the spar from her stem head and no stay, as every other ship's. And the polacre
    called the tartane is drawn as she was."""

    def one_off(sprit, heads):
        heads[0]["corners_m"][0][1] += 0.2

    def end_off(sprit, heads):
        sprit["height_m"] += 0.2

    def one_alone(sprit, heads):
        for sail in heads[1:]:
            sail["corners_m"][0][0] = 12.0  # tacked inside her stem

    def near_the_head(sprit, heads):
        for sail in heads:
            sail["corners_m"][0][1] += 1.2
        sprit["height_m"] += 1.2

    for change in (one_off, end_off, one_alone, near_the_head):
        got = run_js(tmp_path, {"graph": _polacre_filed(change)}, THROUGH_STEM)
        hx, hz = graph_of(POLACRE)["hull"]["profile"]["stem_m"][-1]
        assert got["pieces"] == [None] and got["lines"] == {}, change.__name__
        assert got["sprit"][0][0] == pytest.approx([hx, 0.0, hz]), change.__name__

    # lifted 0.9 m, more than half a metre under her stem head still, she goes through it
    def lifted(sprit, heads):
        for sail in heads:
            sail["corners_m"][0][1] += 0.9
        sprit["height_m"] += 0.9

    assert run_js(tmp_path, {"graph": _polacre_filed(lifted)}, THROUGH_STEM)["pieces"][0] == "heel"

    # two sails to a stay, one tacked a metre farther out along the spar: the stay lands at that
    def farther_out(sprit, heads):
        (storm,) = [s for s in heads if s["id"] == "fore.storm_staysail"]
        slope = sprit["height_m"] - storm["corners_m"][0][1]
        slope /= max(s["corners_m"][0][0] for s in heads) - storm["corners_m"][0][0]
        storm["corners_m"][0] = [storm["corners_m"][0][0] + 1.0, storm["corners_m"][0][1] + slope]

    got = run_js(tmp_path, {"graph": _polacre_filed(farther_out)}, THROUGH_STEM)
    assert got["lines"]["fore.stay"]["pts"][1][0] == pytest.approx(16.95 + 1.0)
    hers = graph_of(POLACRE)
    called = {k: v for k, v in graph_of(TARTANE).items() if k in ("id", "name", "class", "type")}
    assert called
    as_she_was = run_js(tmp_path, {"graph": hers}, THROUGH_STEM)
    assert run_js(tmp_path, {"graph": {**hers, **called}}, THROUGH_STEM) == as_she_was


@needs_node
@pytest.mark.parametrize("path", PROFILED)
def test_a_spar_laid_on_the_head_is_drawn_on_its_filed_line(tmp_path, path):
    """Package 135 (the owner's V-g48): `head_spar_m`, the middle line of a boomkin laid on a
    beak, is where the bowsprit is drawn, in one piece from its heel to its end, whatever its own
    figures give and whoever she is; no head stay is drawn for it, the polacre's line of tacks
    passed over. Without the key every ship's bow is as the test above has it."""
    graph = copy.deepcopy(graph_of(path))
    (hx, hz) = graph["hull"]["profile"]["stem_m"][-1]
    line = [[hx, hz - 1.0], [hx + 9.5, hz - 0.2]]
    graph["hull"]["profile"]["head_spar_m"] = line
    got = run_js(tmp_path, {"graph": graph}, THROUGH_STEM)
    assert got["pieces"] == [None] and got["lines"] == {}
    assert got["sprit"] == [[pytest.approx([x, 0.0, z]) for x, z in line]]


@needs_node
def test_no_stay_is_drawn_to_a_spar_that_no_longer_stands(tmp_path):
    """Her bowsprit gone, or her fore mast: a wreck, or cleared away, carries no stay. Her head
    stays want both; the bobstay, which is the bowsprit's own, wants that alone."""
    ship = make_ship(POLACRE)
    data = ship_state(ship)
    whole = {"fore.stay", "jib.stay", "outer_jib.stay", "bobstay"}
    assert set(run_js(tmp_path, data, THROUGH_STEM)["lines"]) == whole
    for spar, left in (("bowsprit", set()), ("fore.mast", {"bobstay"})):
        for state in ("wrecked", "cleared"):
            struck = copy.deepcopy(data)
            (hers,) = [s for s in struck["snap"]["spars"] if s["id"] == spar]
            hers["state"] = state
            got = run_js(tmp_path, struck, THROUGH_STEM)
            assert set(got["lines"]) == left, (spar, state)


# A beak given the cutter in memory (nudge 104: the tartane's beak, on files not yet committed): a
# knee from just forward of her stem, as the tartane's leaves hers above the water, rising forward
# to its top at the height given. Under her rail at the stem (2.44 m), at her file's end, 2.10 m, as
# the tartane's file has her éperon's end at her beak's top; over it, at 2.70, under her stem head
BEAK_TOP_M = {"under the rail": 2.10, "over the rail": 2.70}
CUTTER_RAIL_AT_STEM_M = 2.44
LEVEL_ON_A_BEAK = """
    const sk = P.buildSkeleton(d.graph, null);
    const sprit = sk.figures.filter(f => f.kind === 'spar' && f.id === 'bowsprit');
    const head = sk.figures.filter(f => f.kind === 'hull' && f.part === 'head' && !f.cls);
    return {heel: sprit[0].pts[0], tip: sprit[sprit.length - 1].pts[1],
            head: head.map(f => Math.max(...f.pts.map(p => p[2])))};
"""


def _cutter_with_a_beak(top: float) -> dict:
    """The cutter's graph with a knee of the head, its top `top` metres above her water, 2.25 m
    forward of her stem; her file's word for her head made the tartane's, a knee."""
    graph = copy.deepcopy(graph_of(CUTTER))
    profile = graph["hull"]["profile"]
    hx = profile["stem_m"][-1][0]
    foot = top - 0.8
    profile["head_m"] = [
        [x_at_height(profile["stem_m"], foot) + 0.1, foot],
        [hx + 0.9, top - 0.25],
        [hx + 1.6, top - 0.08],
        [hx + 2.25, top],
    ]
    profile["form"]["head"] = "knee"
    return graph


@needs_node
@pytest.mark.parametrize("where", list(BEAK_TOP_M))
def test_a_level_spar_on_a_beak_is_laid_on_its_top_and_on_no_head_over_the_rail(tmp_path, where):
    """A level spar on a hull with a head is rooted on the head's top where that stands under the
    rail at the stem (`levelRoot`): the drawing runs the top level back to the stem (`headFigures`),
    and the spar lies on it, as the tartane's éperon on her beak (the berthelot laid on it: her
    design's §4.3). A head over the rail there leaves the spar at the rail, as before. Old beside
    new, the cutter with a beak under her rail: her spar at her rail, 2.44 m, 0.34 m over the beak's
    top; now on it, at 2.10, level. On the tartane's files (her builder's, read): her éperon at her
    bow rail, 3.67 m, 0.82 m over her beak's top; now on it, at 2.85, her sheet's height."""
    top = BEAK_TOP_M[where]
    graph = _cutter_with_a_beak(top)
    got = run_js(tmp_path, {"graph": graph}, LEVEL_ON_A_BEAK)
    root = min(top, CUTTER_RAIL_AT_STEM_M)
    hx = graph["hull"]["profile"]["stem_m"][-1][0]
    assert got["heel"] == pytest.approx([hx, 0.0, root], abs=1e-9)
    assert got["tip"][2] == pytest.approx(root, abs=1e-9)  # level
    assert len(got["head"]) == 2  # the head drawn, a side each, its top the knee's
    assert got["head"] == pytest.approx([top, top], abs=1e-9)


def sheeted_off(data: dict) -> dict:
    """The sails set, sheeted off as the world has them by the wind at 60 degrees (the smack's
    head sails about 50 degrees, her main sail 70), for a state with no world behind it."""
    for sail in data["snap"]["sails"]:
        if sail["state"] == "set":
            sail["sheet_angle"] = math.radians(70.0 if sail["id"] == "main.sail" else 50.0)
    return data


@needs_node
@pytest.mark.parametrize("path", PROFILED)
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_a_sheet_that_comes_across_her_is_drawn_at_the_depth_of_its_far_end(tmp_path, path, tack):
    """A weather sheet runs from the lee clew across her to the weather rail. Its end at the datum
    hid it under the rail; on the rail it shows, and at its middle's depth it was painted over a
    sail its clew stands behind and stopped in the middle of the cloth (the smack's jib's and
    staysail's over her main sail, abaft the weather beam). It takes the depth of its far end, from
    every side; a line on one side keeps its middle's."""
    got = run_js(
        tmp_path,
        sheeted_off(fully_dressed(path, tack)),
        """
        const sk = P.buildSkeleton(d.graph, d.snap);
        const out = [];
        [0, 45, 90, 135, 180, 225, 270, 315].forEach(deg => {
          P.project(sk, deg * Math.PI / 180, 0.1).figures.forEach(g => {
            if (g.kind === 'line' && g.cls === 'sheet') {
              out.push({id: g.id, depth: g.depth, ends: g.pts.map(p => p.depth)});
            }
          });
        });
        return {out: out, across: sk.figures.filter(f => f.kind === 'line' && f.cls === 'sheet' &&
                                                          f.pts[0][1] * f.pts[1][1] < 0)
                                            .map(f => f.id),
                flagged: sk.figures.filter(f => f.sortFar).map(f => f.id)};
        """,
    )
    assert bool(got["across"]) == (path not in NO_HEAD_SAIL), path
    assert sorted(got["flagged"]) == sorted(got["across"])
    for line in got["out"]:
        want = max(line["ends"]) if line["id"] in got["across"] else sum(line["ends"]) / 2.0
        assert line["depth"] == pytest.approx(want), line["id"]


@needs_node
@pytest.mark.parametrize("facing", [210, 225, 240])
def test_the_smacks_weather_sheets_go_behind_her_main_sail_abaft_the_weather_beam(tmp_path, facing):
    """The picture that showed it: on the weather quarter her head sails' clews stand behind her
    main sail, and their weather sheets go behind it, not over the cloth."""
    got = run_js(
        tmp_path,
        sheeted_off(fully_dressed(SMACK, "larboard")),
        f"""
        const scene = P.project(P.buildSkeleton(d.graph, d.snap), {facing} * Math.PI / 180, 0.03);
        return scene.figures.map(g => g.kind + ' ' + g.id);
        """,
    )
    main_sail = got.index("sail main.sail")
    assert got.index("line jib.sheet.larboard") < main_sail
    assert got.index("line fore.staysail.sheet.larboard") < main_sail


AS_BEFORE = [*BOATS, *WITHOUT_PROFILE]


@needs_node
@pytest.mark.parametrize("case", WITHOUT_PROFILE)
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_with_no_profile_the_lines_come_down_as_before(tmp_path, case, tack):
    """A graph with no profile: each line that comes down ends half the beam out at the datum,
    where the hull it is drawn on has its rail, with no x held, but a settee's one sheet, at its
    block on the datum (`settee_block`; the bilander's, package 75, B4); a stay led to the stem
    lands at half her length or her bowsprit's heel, at the datum. The boats were here until
    package 82 drew each from her own profile; their lug's sheet now ends on her gunwale with the
    rest (`test_each_line_that_comes_down_ends_on_her_drawn_rail`)."""
    data = fully_dressed(case.removesuffix(BARE), tack)
    if case.endswith(BARE):
        without_profile(data)
    graph, hull = data["graph"], data["graph"]["hull"]
    got = run_js(tmp_path, data, LINE_ENDS)
    assert got["lines"]
    came_down = set()
    for line in got["lines"]:
        if where_it_ends(line, graph, got["spars"], tack) != "elsewhere":
            continue
        came_down.add(line["id"])
        x = lead_x(line, graph, got, on_a_profile=False)
        end = [line["pts"][1][0], abs(line["pts"][1][1]), line["pts"][1][2]]
        assert end == pytest.approx([x, hull["beam_m"] / 2.0, hull["deck_height_m"]]), line["id"]
    assert LINES_ON_THE_RAIL[case.removesuffix(BARE)] <= came_down
    (bowsprit,) = [s for s in graph["spars"] if s["class"] == "bowsprit"]
    stem_x = min(hull["length_waterline_m"] / 2.0, bowsprit["x_m"])
    fore = max((s for s in graph["spars"] if s["class"] == "mast"), key=lambda s: s["x_m"])
    hers = [q for q in graph["lines"] if q["class"] == "stay" and q["of"] == fore["id"]]
    for line in graph["lines"]:
        if line["class"] == "stay" and line["of"] == fore["id"]:
            stay = got["stays"][line["id"]]
            foot = [stem_x, 0.0, hull["deck_height_m"]]
            if on_its_own_stay(line["id"]) and len(hers) > 1:
                foot = got["spars"]["bowsprit"]["b"]
            assert stay["foot"] == pytest.approx(foot), line["id"]
            for sail in got["sails"].values():
                if sail.get("stay") == line["id"] and not sail["cut"]:
                    want = [
                        f + (h - f) * JIB_TACK_FRACTION
                        for f, h in zip(stay["foot"], stay["head"], strict=True)
                    ]
                    assert sail["corners"][0] == pytest.approx(want), line["id"]


@needs_node
@pytest.mark.parametrize("case", AS_BEFORE)
def test_with_no_profile_a_sheet_across_her_keeps_its_middles_depth(tmp_path, case):
    """Under the datum's rule a graph with no profile draws as it did: a weather sheet there ends
    on the hull it is drawn on, and takes no depth but its middle's."""
    data = sheeted_off(fully_dressed(case.removesuffix(BARE), "larboard"))
    if case.endswith(BARE):
        without_profile(data)
    got = run_js(
        tmp_path,
        data,
        """
        const sk = P.buildSkeleton(d.graph, d.snap);
        return {across: sk.figures.filter(f => f.kind === 'line' && f.cls === 'sheet' &&
                                                f.pts[0][1] * f.pts[1][1] < 0).map(f => f.id),
                flagged: sk.figures.filter(f => f.sortFar).map(f => f.id)};
        """,
    )
    assert bool(got["across"]) == (
        case in WITHOUT_PROFILE and case.removesuffix(BARE) not in NO_HEAD_SAIL
    )
    assert not got["flagged"]


@needs_node
@pytest.mark.parametrize("path", PILOT)
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_with_no_stations_served_a_line_ends_on_the_rail_her_profile_draws(tmp_path, path, tack):
    """Where the graph serves no stations the drawn rail is the profile's own (`profileHull`)."""
    data = fully_dressed(path, tack)
    del data["graph"]["hull"]["stations"]
    got = run_js(
        tmp_path,
        data,
        """
        const sk = P.buildSkeleton(d.graph, d.snap);
        const H = P.profileHull(d.graph.hull.profile);
        return sk.figures.filter(f => f.kind === 'line' && f.cls === 'sheet' &&
                                      f.id.startsWith('main.course')).map(f => {
          const pts = H.station(f.pts[1][0]).pts;
          return {end: f.pts[1], top: pts[pts.length - 1]};
        });
        """,
    )
    assert len(got) == 2
    for line in got:
        assert line["end"][2] == pytest.approx(line["top"][0], abs=1e-9)
        assert abs(line["end"][1]) == pytest.approx(line["top"][1], abs=1e-9)
        assert line["top"][1] > 0.0


@needs_node
@pytest.mark.parametrize("path", [CUTTER, SMACK, BRIG])
def test_with_no_stations_served_a_head_sail_is_tacked_on_the_stem_head_as_before(tmp_path, path):
    """Where the graph serves no stations the tack comes to the same place on the rail her profile
    draws, within a millimetre of where the stations put it."""
    data = fully_dressed(path, extra=tuple(STEM_TACKED[path] - {"storm_jib"}))
    served = run_js(tmp_path, data, LINE_ENDS)
    del data["graph"]["hull"]["stations"]
    bare = run_js(tmp_path, data, LINE_ENDS)
    for sid in STEM_TACKED[path] - {"storm_jib"}:
        at = served["sails"][sid]["corners"][0]
        assert bare["sails"][sid]["corners"][0] == pytest.approx(at, abs=0.001), sid
        assert at[2] == pytest.approx(STEM_TACK_Z_M[path], abs=0.005), sid


FRAME_AND_NUMBERS = """
    const FACINGS = [0, 30, 90, 150, 270];
    const out = {notNumbers: [], frames: {}, linesOut: [], over: []};
    Object.keys(d).forEach(state => {
      const sk = P.buildSkeleton(d[state].graph, d[state].snap);
      const walk = (f, v) => {
        if (Array.isArray(v)) v.forEach(u => walk(f, u));
        else if (typeof v === 'number' && !Number.isFinite(v)) {
          out.notNumbers.push(state + ' ' + f.id);
        }
      };
      sk.figures.forEach(f => { walk(f, f.pts); walk(f, f.path); walk(f, f.corners); });
      FACINGS.forEach(deg => {
        const f = deg * Math.PI / 180;
        const scene = P.project(sk, f, 0);
        const frame = P.project({figures: [], frame: sk.frame}, f, 0).bounds;
        (out.frames[deg] = out.frames[deg] || []).push(frame);
        scene.figures.forEach(g => (g.pts || []).forEach(p => {
          if (!Number.isFinite(p.x + p.y)) out.notNumbers.push(state + ' ' + g.id);
          if (g.kind === 'line' && (p.x < frame.minX - 1e-6 || p.x > frame.maxX + 1e-6 ||
                                    p.y < frame.minY - 1e-6 || p.y > frame.maxY + 1e-6)) {
            out.linesOut.push(g.id);
          }
        }));
        ['minX', 'maxX', 'minY', 'maxY'].forEach(k => {
          if (Math.abs(scene.bounds[k] - frame[k]) > 1e-6) {
            out.over.push(state + ' ' + deg + ' ' + k);
          }
        });
      });
    });
    return out;
"""
# Whose lugs, drawn from their corners, stand over the frame with their yards (the lugger's by 0.82
# m, the boats' by 1.33 to 2.11 m at the peak), as they did before this step: every other file's
# figures lie within it. What moved was the lugger's mizen sheet, 2.48 m over it on the quarter.
OVER_THE_FRAME = {LUGGER, *BOATS}


@needs_node
@pytest.mark.parametrize("path", [*PROFILED, *BOATS])
def test_the_frame_is_unmoved_across_states_and_no_figure_lacks_a_number(tmp_path, path):
    """The fixed scale (spec M3 §9 item 14), on the ten and the boats, on the one graph the page
    reads: the frame's bounds are the same as she starts and dressed on either tack, every line
    that comes down ends within them, and on all but `OVER_THE_FRAME` every figure does; and no
    figure has a number that is not one, in the skeleton or projected. The facings are those the
    frame holds by its four directions: on the quarter at 45 degrees a yard braced to its limit
    reaches past them, by 0.44 m on the brigs, 4.65 on the 64 and 6.17 on the razee, as before."""
    graph = graph_of(path)
    states = {
        "as she starts": ship_state(make_ship(path)),
        "larboard": fully_dressed(path, "larboard"),
        "starboard": fully_dressed(path, "starboard"),
    }
    for state in states.values():
        state["graph"] = graph
    got = run_js(tmp_path, states, FRAME_AND_NUMBERS)
    assert not got["notNumbers"], sorted(set(got["notNumbers"]))[:8]
    for frames in got["frames"].values():
        for frame in frames:
            assert frame == pytest.approx(frames[0], abs=1e-9)
    assert not set(got["linesOut"]) & LINES_ON_THE_RAIL.get(path, set())
    if path in OVER_THE_FRAME:
        assert got["over"]
    else:
        assert not got["over"], got["over"][:8]


@needs_node
@pytest.mark.parametrize("path", PROFILED)
def test_the_lines_come_down_on_the_rail_as_the_game_serves_her(tmp_path, path):
    """Through the game's own doors (`/api/ship`, `/api/state`), a tick on: the served stations
    and the state's yards and sails, and each brace and sheet on the rail or up in the rig."""
    pytest.importorskip("fastapi")
    from own_page import PageClient

    from freesail.ui.server import Driver, create_app

    scenario = Scenario(wind_from_deg=0.0, wind_speed_kn=15.0, ship_heading_deg=90.0)
    world = make_world(7, path, scenario)
    for sid in world.ship.groups["plain sail"]:
        world.ship.sails[sid].state = SailState.SET
    world.tick()
    with PageClient(create_app(Driver(world))) as client:
        data = {"graph": client.get("/api/ship").json(), "snap": client.get("/api/state").json()}
    assert data["snap"]["ship"]["tack"] == "larboard"
    got = run_js(tmp_path, data, LINE_ENDS)
    on_the_rail = assert_every_end_is_on_the_rail_or_up_in_the_rig(got, data["graph"], "larboard")
    assert on_the_rail
    assert on_the_rail <= LINES_ON_THE_RAIL[path]


# ---------------------------------------------------------------------------
# Package 75 (B5.4, docs/design/Design-ShipsEngineExtensions.md §6.3 to §6.5): the settee on its
# yard, on the fixture `brig_with_settee()` (tests/rig_fixtures.py); the bilander's own file is
# B4's, her settee's sheet to its block among the lines on the rail above (`SHEETED_TO_A_BLOCK`)
# ---------------------------------------------------------------------------

SETTEE = "main.settee"
SETTEE_YARD = "main.lug_yard"
DRY_YARD = "main.yard"
LUG_LEE_OF_BEAM = 0.03  # client/projection.js: LUG_LEE_OF_MAST_OF_BEAM, the slings off the mast
YARD_BEFORE_OF_BEAM = 0.05  # client/projection.js: YARD_BEFORE_MAST_OF_BEAM
DERRICK_ALONG = 2.0 / 3.0  # client/projection.js: SETTEE_DERRICK_ALONG
# The trim's block for a settee's cut and the block drawn lie this far apart on the fixture
# (measured, 2026-11-07: 0.33 m, nearly all athwartships), since the trim swings the clew about the
# tack on the centreline and the drawing swings the whole cut about its slings (D5(a))
BLOCK_FROM_THE_TRIMS_M = 0.5


def settee_by_the_wind(
    tack: str,
    sheet_deg: float = 20.0,
    state: SailState = SailState.SET,
    side: str | None = None,
    lowered: bool = False,
) -> dict:
    """`brig_with_settee()` under plain sail on `tack`, the settee in `state` sheeted `sheet_deg`
    off the centreline, its yard on `side` of the mast (the lee of `tack` unless named), lowered on
    deck to be dipped where `lowered`, her square yards square: the graph and snapshot, the
    snapshot's `yard_lowered` only while it is true, as the game serves it (Ext §6.4)."""
    ship = brig_with_settee()
    for sid in ship.groups["plain sail"]:
        ship.sails[sid].state = SailState.SET
    settee = ship.sails[SETTEE]
    set_sheet_angle(ship, settee, math.radians(sheet_deg))
    settee.state = state
    settee.lug_side = side or ("larboard" if tack == "starboard" else "starboard")
    settee.yard_lowered = lowered
    sign = 1.0 if tack == "starboard" else -1.0
    data = ship_state(ship, awa=math.radians(50.0) * sign, tack=tack)
    for s in data["snap"]["sails"]:
        if ship.sails[s["id"]].yard_lowered:
            s["yard_lowered"] = True
    return data


SETTEE_FIGURES = """
    const sk = P.buildSkeleton(d.graph, d.snap);
    const y = sk.spars['main.lug_yard'], m = sk.spars['main.mast'], dry = sk.spars['main.yard'];
    const pieces = sk.figures.filter(f => f.id === 'main.settee');
    const fig = id => sk.figures.filter(f => f.id === id)[0] || null;
    return {
      throat: y.a, peak: y.b, sling: y.centre, hoist: y.hoist, onDeck: !!y.onDeck,
      mx: m.xAt(y.centre[2]), masthead: m.head,
      yardFig: fig('main.lug_yard').pts,
      dry: dry.centre, dryFig: fig('main.yard').pts, dryHoist: fig('main.yard').hoist,
      topsail: fig('main.topsail') ? fig('main.topsail').corners : null,
      pieces: pieces.map(f => f.piece || ''), state: pieces.length ? pieces[0].state : null,
      corners: pieces.length ? pieces[0].corners : null,
      path: [].concat(...pieces.map(f => P.flattenPath(f.path))),
      lines: sk.figures.filter(f => f.kind === 'line' && (f.of === 'main.settee' ||
        f.of === 'main.lug_yard')).map(f => ({id: f.id, cls: f.cls, pts: f.pts})),
    };
"""


def _settee_of(graph: dict) -> tuple[dict, float, float]:
    sail = next(s for s in graph["sails"] if s["id"] == SETTEE)
    return sail, graph["hull"]["deck_height_m"], graph["hull"]["beam_m"]


def _main_mast_x(graph: dict, z: float) -> float:
    """The main mast's raked line's x at height z above the water (`client/projection.js`'s
    `xAt`)."""
    mast = next(s for s in graph["spars"] if s["id"] == "main.mast")
    deck = graph["hull"]["deck_height_m"]
    return mast["x_m"] - math.tan(mast.get("rake") or 0.0) * (z - deck)


def _slings_of(graph: dict) -> tuple[float, float]:
    """The point a third along the settee's head from the throat, (x, height above the deck), on
    the file's corners: where it is slung (D5(a); Ext §5.1)."""
    sail, _deck, _beam = _settee_of(graph)
    _tack, (hx, hz), (px, pz), _clew = sail["corners_m"]
    return hx + (px - hx) / 3.0, hz + (pz - hz) / 3.0


def _lee(tack: str) -> float:
    return 1.0 if tack == "larboard" else -1.0  # +1 starboard


def served_deck_at(hull: dict, x: float) -> float:
    """The drawn deck's height at `x` (`client/projection.js`'s `deckAt`, freesail/ship/profile.py's
    `deck_at`) on the served profile's decks, or the datum on a graph with none."""
    decks = (hull.get("profile") or {}).get("decks_m")
    if not decks:
        return hull["deck_height_m"]
    return deck_at(SimpleNamespace(decks_m=tuple(decks.items())), x)


def settee_block(graph: dict, tack: str) -> list:
    """Where the settee's sheet is drawn to (Ext §5.9 with the lead's ruling on the bilander's §17
    lead item 4): a fathom abaft the clew at the sail's floor and abreast of it, by the trim's own
    floor and lead (`TRIM_RANGE`, `LOOSE_FOOTED_LEAD_AFT_M`), with the cut swung as it is drawn on
    the good hand, about the main mast's raked line through its slings (package 90, V-l), the
    slings on the lee side of the mast; on the drawn deck there, read from the served graph (the
    fixture's or a file's), or on the datum with no profile."""
    sail, deck, beam = _settee_of(graph)
    sx, sz = _slings_of(graph)
    lee = _lee(tack)
    sling = [_main_mast_x(graph, deck + sz), lee * LUG_LEE_OF_BEAM * beam, deck + sz]
    clew = _about_the_mast(
        sail["corners_m"][3], sx, deck, sling, _main_mast_run(graph), -lee * TRIM_RANGE["lug"][0]
    )
    x = clew[0] - LOOSE_FOOTED_LEAD_AFT_M
    return [x, clew[1], served_deck_at(graph["hull"], x)]


def _main_mast_run(graph: dict) -> float:
    """The main mast's raked line's run fore and aft in a metre's rise (`xAt`): negative, raked
    aft."""
    deck = graph["hull"]["deck_height_m"]
    return _main_mast_x(graph, deck + 1.0) - _main_mast_x(graph, deck)


def _mast_beside_the_cloth(drawn: list, lee: float, pts: list) -> list:
    """How far each point lies from the plane of a cut's drawn tack, throat and peak (`drawn`,
    [tack, throat, peak, clew]), to leeward of it positive."""
    t, h, k = drawn[:3]
    up_head = [b - a for a, b in zip(t, h, strict=True)]
    n = _cross3(up_head, [b - a for a, b in zip(t, k, strict=True)])
    if lee * n[1] < 0.0:
        n = [-ni for ni in n]
    size = math.hypot(*n)
    return [sum(ni * (pi - ti) for ni, pi, ti in zip(n, p, t, strict=True)) / size for p in pts]


@needs_node
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_the_settee_unswung_lies_on_its_files_corners_slung_on_the_mast(tmp_path, tack):
    """Ext §6.3, §6.5: with its sheet at no angle the settee lies on the file's corners within
    0.1 m fore and aft and to the millimetre in height, its slings a third along its head from the
    throat (D5(a)) on the main mast's raked line at their height, which the corners' contract puts
    within 0.1 m of it (Ext §5.1), and a mast's half-diameter to leeward of it, as a lug's."""
    data = settee_by_the_wind(tack)
    for s in data["snap"]["sails"]:
        if s["id"] == SETTEE:
            s["sheet_angle"] = 0.0
    got = run_js(tmp_path, data, SETTEE_FIGURES)
    sail, deck, beam = _settee_of(data["graph"])
    sx, sz = _slings_of(data["graph"])
    lee = _lee(tack)
    drawn = [got["corners"][i] for i in (3, 0, 1, 2)]  # tack, throat, peak, clew
    for p, (x, z) in zip(drawn, sail["corners_m"], strict=True):
        assert abs(p[0] - x) <= 0.1
        assert p[1] == pytest.approx(lee * LUG_LEE_OF_BEAM * beam)
        assert p[2] == pytest.approx(deck + z, abs=1e-3)
    sling = got["sling"]
    assert sling[0] == pytest.approx(got["mx"])
    assert sling[0] == pytest.approx(_main_mast_x(data["graph"], sling[2]))
    assert abs(sling[0] - sx) <= 0.1 and sling[2] == pytest.approx(deck + sz)
    third = [a + (b - a) / 3.0 for a, b in zip(drawn[1], drawn[2], strict=True)]
    assert sling == pytest.approx(third)
    assert got["throat"] == pytest.approx(drawn[1]) and got["peak"] == pytest.approx(drawn[2])
    assert got["hoist"] == 1 and not got["onDeck"]


@needs_node
@pytest.mark.parametrize("sheet_deg", [8.0, 30.0, 85.0])
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_the_settee_swung_by_its_sheet_lies_to_leeward_on_its_cut(tmp_path, tack, sheet_deg):
    """Ext §6.3 and package 90 (V-l, the owner's ruling of 2026-12-05): set on the good hand, its
    yard to leeward, the cut swung whole by its sheet's angle to the lee of the tack about the main
    mast's raked line through its slings, on either tack: each corner where that swing puts it,
    every length kept; the mast's line beside the plane of the swung tack, throat and peak, to
    windward of it as far at the deck as at the slings; the peak and the clew to leeward, the tack
    to windward of the clew; the yard along the head; cut at the mast in two pieces while the mast
    stands within the cloth. As at 5aac478 it swung about its slings' upright, each corner as high
    as the file has it, and the mast's line below the slings came through that plane: at the deck
    0.19 m to windward of it at 8 degrees, 0.02 m to leeward at 30 and 0.46 m at 85 (0.26, 0.22 and
    0.02 m to windward at the slings)."""
    data = settee_by_the_wind(tack, sheet_deg)
    got = run_js(tmp_path, data, SETTEE_FIGURES)
    sail, deck, _beam = _settee_of(data["graph"])
    sx, _sz = _slings_of(data["graph"])
    lee = _lee(tack)
    sling = got["sling"]
    drawn = [got["corners"][i] for i in (3, 0, 1, 2)]  # tack, throat, peak, clew
    run, turn = _main_mast_run(data["graph"]), -lee * math.radians(sheet_deg)
    for p, q in zip(drawn, sail["corners_m"], strict=True):
        assert p == pytest.approx(_about_the_mast(q, sx, deck, sling, run, turn), abs=1e-6)
    foot = [_main_mast_x(data["graph"], deck), 0.0, deck]
    top = [_main_mast_x(data["graph"], sling[2]), 0.0, sling[2]]
    side = _mast_beside_the_cloth(drawn, lee, [foot, top])
    assert side[0] == pytest.approx(side[1], abs=1e-9) and side[0] < 0.0
    peak = drawn[2]
    assert peak[1] * lee > 0.5 and drawn[3][1] * lee > 0.5
    assert drawn[0][1] * lee < drawn[3][1] * lee
    assert got["yardFig"] == [pytest.approx(drawn[1]), pytest.approx(drawn[2])]
    yard = next(s for s in data["graph"]["spars"] if s["id"] == SETTEE_YARD)
    assert math.dist(got["throat"], got["peak"]) == pytest.approx(yard["length_m"], abs=0.01)
    if sheet_deg < 60.0:
        assert sorted(got["pieces"]) == ["abaft", "forward"]
    assert got["state"] == "set" and got["hoist"] == 1


@needs_node
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_with_its_yard_on_the_weather_side_the_settee_lies_against_the_mast_to_leeward(
    tmp_path, tack
):
    """Ext §5.5 step 3: through the wind and until it is dipped the yard hangs on the old side,
    now the weather side, and the one sheet lies the sail to the new lee (`read_sheet`), so that it
    lies against the mast: drawn with its slings a mast's half-diameter to windward of the mast,
    the cloth swung to leeward by its sheet, its sheet to the lee block. Dipped, the yard comes to
    the lee side and the slings with it (the cases above). On this hand the cut swings about its
    slings' upright, each corner as high as the file has it: package 90 (V-l) swings the good hand
    alone about the mast's raked line. As at 5aac478 the two hands were the same cut and the same
    swing, moved across by the mast's diameter."""
    lee = _lee(tack)
    weather = run_js(tmp_path, settee_by_the_wind(tack, side=tack), SETTEE_FIGURES)
    data = settee_by_the_wind(tack)
    leeward = run_js(tmp_path, data, SETTEE_FIGURES)
    across = LUG_LEE_OF_BEAM * data["graph"]["hull"]["beam_m"]
    assert weather["sling"][1] == pytest.approx(-lee * across)
    assert leeward["sling"][1] == pytest.approx(lee * across)
    assert weather["sling"][0] == pytest.approx(weather["mx"])
    peak, clew = weather["corners"][1], weather["corners"][2]
    assert peak[1] * lee > 0.5 and clew[1] * lee > 0.5  # the cloth to leeward of the tack
    # about the slings' upright, by the fixture's 20 degrees
    sail, deck, _beam = _settee_of(data["graph"])
    sx, _sz = _slings_of(data["graph"])
    ca, sa = math.cos(math.radians(20.0)), math.sin(math.radians(20.0))
    drawn = [weather["corners"][i] for i in (3, 0, 1, 2)]  # tack, throat, peak, clew
    for p, (x, z) in zip(drawn, sail["corners_m"], strict=True):
        want = [weather["sling"][0] + (x - sx) * ca, -lee * (across + (x - sx) * sa), deck + z]
        assert p == pytest.approx(want, abs=1e-6)
    (sheet,) = [ln["pts"] for ln in weather["lines"] if ln["cls"] == "sheet"]
    assert sheet[1] == pytest.approx(settee_block(data["graph"], tack))


@needs_node
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_the_settee_is_on_deck_only_while_its_yard_is_lowered(tmp_path, tack):
    """Ext §6.3, §6.5: a settee's yard stays aloft to set, take in and furl its sail, and comes down
    on deck only to be dipped. Lowered (`yard_lowered`, served only then), the yard and the sail lie
    along the deck below the deck and a metre, as a lowered lug's. In the gear and not lowered, the
    yard stays where it was set and the sail hangs under it aloft in festoons, straight down by the
    gear's share (IN_GEAR_DEPTH) of its depth square to the yard, deepest by 1.3 of that between its
    festoons, clear above its foot. Furled, a bundle along the yard aloft, no sheet drawn. The
    lugger's lug, in the gear, lies on deck as before (the lug's case above)."""
    graph = settee_by_the_wind(tack)["graph"]
    deck = graph["hull"]["deck_height_m"]
    set_ = run_js(tmp_path, settee_by_the_wind(tack), SETTEE_FIGURES)
    lowered = run_js(
        tmp_path,
        settee_by_the_wind(tack, state=SailState.IN_THE_GEAR, lowered=True),
        SETTEE_FIGURES,
    )
    gear = run_js(tmp_path, settee_by_the_wind(tack, state=SailState.IN_THE_GEAR), SETTEE_FIGURES)
    furled = run_js(tmp_path, settee_by_the_wind(tack, state=SailState.FURLED), SETTEE_FIGURES)

    assert lowered["onDeck"] and lowered["hoist"] == 0
    for p in [lowered["throat"], lowered["peak"], *lowered["path"]]:
        assert p[2] < deck + 1.0 and p[1] == pytest.approx(0.0)
    assert not [ln for ln in lowered["lines"] if ln["cls"] == "lift"]  # the derrick is not drawn

    tack_z = set_["corners"][3][2]
    assert min(p[2] for p in set_["path"]) < tack_z + 0.5  # set, down to its foot
    for got in (gear, furled):
        assert not got["onDeck"] and got["hoist"] == 1
        assert got["throat"] == pytest.approx(set_["throat"])
        assert got["peak"] == pytest.approx(set_["peak"])
    throat, peak = gear["throat"], gear["peak"]
    # the depth square to the yard: the clew's distance from the head, on the file's corners
    sail, _deck, _beam = _settee_of(graph)
    _t, (hx, hz), (px, pz), (cx, cz) = sail["corners_m"]
    deep = abs((px - hx) * (cz - hz) - (pz - hz) * (cx - hx)) / math.hypot(px - hx, pz - hz)
    hang = GEAR_DEPTH * deep
    run = math.hypot(peak[0] - throat[0], peak[1] - throat[1])
    drops = []
    for p in gear["path"]:
        along = math.hypot(p[0] - throat[0], p[1] - throat[1]) / run
        drops.append(throat[2] + along * (peak[2] - throat[2]) - p[2])
    assert min(drops) >= -1e-6 and hang - 1e-6 <= max(drops) <= 1.3 * hang + 1e-6
    assert min(p[2] for p in gear["path"]) > tack_z + 1.0
    assert gear["state"] == "in_the_gear"
    assert furled["state"] == "furled"
    bundle = 0.25 + 0.03 * math.dist(throat, peak)
    assert max(_off_the_segment(p, throat, peak) for p in furled["path"]) <= bundle + 1e-6
    assert not [ln for ln in furled["lines"] if ln["cls"] == "sheet"]


@needs_node
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_the_settees_sheet_leads_to_its_block_a_fathom_abaft_its_clew_at_its_floor(tmp_path, tack):
    """Ext §5.9 and §6.3 with the lead's ruling (the bilander's §17 lead item 4): the one sheet runs
    from the clew to a block on the deck a fathom abaft where the clew stands at the sail's floor
    and abreast of it, on the lee side, by the trim's own floor and lead (`settee_block`); hauled
    flat aft to the floor it leads straight aft a fathom. The block is a fitting: the same set at
    any sheet, with the yard either side, in the gear (the sheet from the clew hauled up in the
    after festoon) and lowered (from the clew on deck); inside her taffrail and her rail; and
    within BLOCK_FROM_THE_TRIMS_M of the trim's block for her cut, which swings the clew about the
    tack. Not to the taffrail on the centreline, Ext §6.3 as designed, which the ruling departs
    from."""
    data = settee_by_the_wind(tack)
    block = settee_block(data["graph"], tack)
    states = {
        "floor": settee_by_the_wind(tack, math.degrees(TRIM_RANGE["lug"][0])),
        "20": data,
        "45": settee_by_the_wind(tack, 45.0),
        "85": settee_by_the_wind(tack, 85.0),
        "weather": settee_by_the_wind(tack, side=tack),
        "gear": settee_by_the_wind(tack, state=SailState.IN_THE_GEAR),
        "lowered": settee_by_the_wind(tack, state=SailState.IN_THE_GEAR, lowered=True),
    }
    got = {k: run_js(tmp_path, v, SETTEE_FIGURES) for k, v in states.items()}
    sheets = {}
    for k, g in got.items():
        (sheets[k],) = [ln["pts"] for ln in g["lines"] if ln["cls"] == "sheet"]
        assert sheets[k][1] == pytest.approx(block, abs=1e-6), k
    clew, end = sheets["floor"]
    assert clew == pytest.approx(got["floor"]["corners"][2])
    lead = [clew[0] - end[0], clew[1] - end[1]]
    assert lead == pytest.approx([LOOSE_FOOTED_LEAD_AFT_M, 0.0], abs=1e-6)
    for k in ("20", "45", "85", "weather"):
        assert sheets[k][0] == pytest.approx(got[k]["corners"][2]), k
    throat, peak = got["gear"]["throat"], got["gear"]["peak"]
    hauled_up = sheets["gear"][0]
    assert min(math.dist(hauled_up, p) for p in got["gear"]["path"]) <= 1e-6
    assert hauled_up[2] < throat[2] + 2.0 / 3.0 * (peak[2] - throat[2])
    # in the after festoon: two-thirds along the head from the throat, the gear's share of the
    # sail's depth square to the yard below it (the gear's case above), not in the fore festoon
    sail, _deck, _beam = _settee_of(data["graph"])
    _t, (hx, hz), (px, pz), (cx, cz) = sail["corners_m"]
    deep = abs((px - hx) * (cz - hz) - (pz - hz) * (cx - hx)) / math.hypot(px - hx, pz - hz)
    after = [t + 2.0 / 3.0 * (p - t) for t, p in zip(throat, peak, strict=True)]
    after[2] -= GEAR_DEPTH * deep
    assert hauled_up == pytest.approx(after, abs=1e-6)
    assert sheets["lowered"][0] == pytest.approx(got["lowered"]["corners"][2])
    # inside her taffrail and her rail, on the lee side
    hull = data["graph"]["hull"]
    assert block[0] > taffrail_of(data["graph"])[0] + 1.0
    assert 0.5 < block[1] * _lee(tack) < abs(rail_end(hull, block[0], 1.0)[1])
    # beside the trim's block, from the tack on the centreline (the same floor and lead)
    ship = brig_with_settee()
    geo = sheet_geometry(ship, ship.sails[SETTEE])
    assert geo.floor == TRIM_RANGE["lug"][0] and geo.lead_aft_m == LOOSE_FOOTED_LEAD_AFT_M
    tack_x = ship.sails[SETTEE].corners_m[0][0]
    trims = [tack_x - geo.arm_m * math.cos(geo.floor) - geo.lead_aft_m, _lee(tack) * geo.offset_m]
    assert math.dist(block[:2], trims) < BLOCK_FROM_THE_TRIMS_M


@needs_node
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_the_settees_derrick_holds_its_yards_after_part_from_the_masthead(tmp_path, tack):
    """The lifts of every yard drawn faint (B5.1): the settee's yard's one, its derrick (the
    martinet, Lescallier 1791 p. 390), from two-thirds of the way from the slings to the peak, as
    the mizen yard's (Steel 1794 vol. I p. 207), up to the main mast's head; none drawn lowered
    (above). No brace; its vangs and ourses not drawn, as no ship's are."""
    got = run_js(tmp_path, settee_by_the_wind(tack, 30.0), SETTEE_FIGURES)
    lifts = [ln for ln in got["lines"] if ln["cls"] == "lift"]
    assert [ln["id"] for ln in lifts] == [f"{SETTEE_YARD}.derrick"]
    foot, top = lifts[0]["pts"]
    sling, peak = got["sling"], got["peak"]
    along = [s + DERRICK_ALONG * (p - s) for s, p in zip(sling, peak, strict=True)]
    assert foot == pytest.approx(along)
    assert top == pytest.approx(got["masthead"])
    assert {ln["cls"] for ln in got["lines"]} == {"lift", "sheet"}


@needs_node
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_the_dry_main_yard_stands_above_the_settee_in_every_state(tmp_path, tack):
    """D40(a); Bil §12.3: the dry main yard, crossed for the main topsail's sheets, is drawn where
    every lower yard is (at its height, slung before its mast), above the settee's slings by the
    file's gap, and does not move as the settee is set either side, clewed up, furled or lowered;
    the main topsail's clews come down to its height. (Braced sharp up with the settee trimmed by
    the same wind, the two yards cross in the drawing: measured and recorded in
    docs/dev/TuningNotes.md, "The settee drawn (package 75, B5.4)", for the lead.)"""
    cases = [
        settee_by_the_wind(tack, 8.0),
        settee_by_the_wind(tack, 85.0),
        settee_by_the_wind(tack, side=tack),
        settee_by_the_wind(tack, state=SailState.IN_THE_GEAR),
        settee_by_the_wind(tack, state=SailState.FURLED),
        settee_by_the_wind(tack, state=SailState.IN_THE_GEAR, lowered=True),
    ]
    got = [run_js(tmp_path, d, SETTEE_FIGURES) for d in cases]
    graph = cases[0]["graph"]
    deck, beam = graph["hull"]["deck_height_m"], graph["hull"]["beam_m"]
    dry = next(s for s in graph["spars"] if s["id"] == DRY_YARD)
    z = deck + dry["height_m"]
    want = [_main_mast_x(graph, z) + YARD_BEFORE_OF_BEAM * beam, 0.0, z]
    _sx, sz = _slings_of(graph)
    for g in got:
        assert g["dry"] == pytest.approx(want) and g["dryHoist"] == 1
        assert g["dryFig"] == [pytest.approx(p) for p in got[0]["dryFig"]]
        assert g["dryFig"][0][1] == pytest.approx(-dry["length_m"] / 2.0)
    assert got[0]["dry"][2] - got[0]["sling"][2] == pytest.approx(dry["height_m"] - sz)
    assert dry["height_m"] - sz > 1.0
    assert all(c[2] == pytest.approx(z) for c in got[0]["topsail"][2:])


@needs_node
@pytest.mark.parametrize("facing_deg", [0.0, 45.0, 90.0, 135.0, 225.0])
def test_the_frame_holds_the_settee_across_states(tmp_path, facing_deg):
    """The fixed scale (spec M3 §9 item 14): every point of the settee, its yard and its lines lies
    within the frame alone, upright or heeled, on either tack, at any sheet, with the yard either
    side, set, clewed up, furled or lowered; and the view's bounds are the same in each."""
    states = {
        f"{tack}-{sheet}-{state.value}": settee_by_the_wind(tack, sheet, state)
        for tack in ("starboard", "larboard")
        for sheet in (8.0, 45.0, 85.0)
        for state in (SailState.SET, SailState.IN_THE_GEAR, SailState.FURLED)
    }
    for tack in ("starboard", "larboard"):
        states[f"{tack}-weather"] = settee_by_the_wind(tack, side=tack)
        states[f"{tack}-lowered"] = settee_by_the_wind(
            tack, state=SailState.IN_THE_GEAR, lowered=True
        )
    body = f"""
        const f = {math.radians(facing_deg)};
        const ours = g => [g.id, g.of].some(i => i === 'main.lug_yard' || i === 'main.settee');
        const out = {{}};
        Object.keys(d).forEach(k => {{
          const sk = P.buildSkeleton(d[k].graph, d[k].snap);
          out[k] = {json.dumps(HEELS)}.map(h => {{
            const proj = P.makeProjector(f, h);
            const fr = sk.frame.map(proj);
            const xs = fr.map(p => p.x), ys = fr.map(p => p.y);
            const box = {{minX: Math.min(...xs), maxX: Math.max(...xs),
                          minY: Math.min(...ys), maxY: Math.max(...ys)}};
            let over = -1e9, n = 0;
            sk.figures.filter(ours).forEach(g => {{
              (g.path ? P.flattenPath(g.path) : g.pts).map(proj).forEach(q => {{
                over = Math.max(over, box.minX - q.x, q.x - box.maxX, box.minY - q.y,
                                q.y - box.maxY);
                n += 1;
              }});
            }});
            return {{frame: box, over: over, n: n, bounds: P.project(sk, f, h).bounds}};
          }});
        }});
        return out;
    """
    got = run_js(tmp_path, states, body)
    first = got[next(iter(got))]
    for name, views in got.items():
        for heel, view, same in zip(HEELS, views, first, strict=True):
            assert view["n"] > 4 and view["over"] <= 1e-6, (name, heel, view["over"])
            for k in ("minX", "maxX", "minY", "maxY"):
                assert view["frame"][k] == pytest.approx(same["frame"][k], abs=1e-6), (name, k)
                assert view["bounds"][k] == pytest.approx(same["bounds"][k], abs=1e-6), (name, k)


# The committed files that carry a settee: the bilander's main (package 75, B4), the key's first
SETTEE_FILES = {BILANDER}


def test_only_the_bilanders_file_carries_a_settee_and_none_starts_with_its_yard_lowered():
    """Ext §6: the settee's branches are reached only by its key, which one committed file carries,
    the bilander's (`SETTEE_FILES`; package 75, B4): her served graph alone names a settee, her
    main's, and no ship starts with a yard lowered, so every other file draws as before. Old: no
    committed file carried the key (B5.4, before her landing)."""
    carries = set()
    for path in EVERY_SHIP:
        ship = make_ship(path)
        served = [s["id"] for s in queries.ship_graph(ship)["sails"] if "settee" in s]
        filed = [s.id for s in ship.sails.values() if s.settee]
        assert served == filed == ([SETTEE] if path in SETTEE_FILES else []), path
        assert not any(s.yard_lowered for s in ship.sails.values()), path
        carries |= {path} if filed else set()
    assert carries == SETTEE_FILES


@needs_node
def test_the_settee_dipped_in_stays_as_the_game_serves_it(tmp_path):
    """Through the game's own doors (`/api/ship`, `/api/state`) and the engine's own tack (Ext
    §5.5, D3(b)): the fixture by the wind on the starboard tack, the settee set to larboard; tacked,
    the yard lowered when the head yards' swing ends, the snapshot serving `yard_lowered` then and
    only then, and the drawing laying the yard and the sail on deck; hoisted on the new lee, the
    snapshot without it, and the settee drawn aloft to starboard, slung to starboard of the mast,
    its sheet to the starboard block."""
    pytest.importorskip("fastapi")
    from own_page import PageClient

    from freesail.ui.server import Driver, create_app

    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=15.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=292.5,
        ship_speed_kn=5.0,
    )
    world = make_world(7, write_ship(brig_with_settee_doc(), tmp_path, "settee"), scenario)
    world.submit("set plain sail")
    world.submit("brace sharp up on the starboard tack")
    for _ in range(600):
        world.tick()
    settee = world.ship.sails[SETTEE]
    assert settee.is_set and settee.lug_side == "larboard" and world.ship.dyn.tack == "starboard"

    def served(client) -> dict:
        return {"graph": client.get("/api/ship").json(), "snap": client.get("/api/state").json()}

    def mine(data: dict) -> dict:
        return next(s for s in data["snap"]["sails"] if s["id"] == SETTEE)

    with PageClient(create_app(Driver(world))) as client:
        before = served(client)
        world.submit("tack ship")
        for _ in range(600):
            world.tick()
            if settee.yard_lowered:
                break
        assert settee.yard_lowered
        down = served(client)
        for _ in range(600):
            world.tick()
            if not settee.yard_lowered:
                break
        assert not settee.yard_lowered and settee.is_set
        world.tick()
        up = served(client)
    graph = before["graph"]
    assert next(s for s in graph["sails"] if s["id"] == SETTEE)["settee"] is True
    assert "yard_lowered" not in mine(before) and "yard_lowered" not in mine(up)
    assert mine(down)["yard_lowered"] is True
    deck, beam = graph["hull"]["deck_height_m"], graph["hull"]["beam_m"]

    first = run_js(tmp_path, before, SETTEE_FIGURES)
    assert first["hoist"] == 1 and first["corners"][2][1] < -0.5  # the clew to larboard
    lowered = run_js(tmp_path, down, SETTEE_FIGURES)
    assert lowered["onDeck"] and all(p[2] < deck + 1.0 for p in lowered["path"])
    hoisted = run_js(tmp_path, up, SETTEE_FIGURES)
    assert up["snap"]["ship"]["tack"] == "larboard" and mine(up)["lug_side"] == "starboard"
    assert hoisted["hoist"] == 1 and hoisted["state"] == "set"
    assert hoisted["sling"][1] == pytest.approx(LUG_LEE_OF_BEAM * beam)
    assert hoisted["corners"][2][1] > 0.5 and hoisted["peak"][1] > 0.5
    (sheet,) = [ln["pts"] for ln in hoisted["lines"] if ln["cls"] == "sheet"]
    assert sheet[1] == pytest.approx(settee_block(graph, "larboard"))


# ---------------------------------------------------------------------------
# Package 90 (V1; docs/design/Plan-Package90.md §6, Design-Package90-Engine.md §2 and §11): the
# whole lateen drawn, keyed as the engine's step A1a keys it (a lateen with `dipping`, not cut at
# the mast; no committed file carries one), on the engine's probes (tests/rig_fixtures.py): the
# tartane probe's great lateen given a cut as the shared cut writes one (tools/ships/lateen.py's
# contract), and the xebec probe's three as filed, with none
# ---------------------------------------------------------------------------

LATEEN = "main.lateen"
LATEEN_YARD = "main.lateen_yard"
CUT_DEG = 30.0  # the test cut's yard to the horizontal, its penne aft and up
CUT_LUFF_M = 0.3  # and its tack's drop under the throat
LATEEN_TILT = 0.8  # client/projection.js: a lateen yard with no cut, radians
LOOSE_FOOT_M = 1.5  # client/projection.js: LOOSE_FOOT_HEIGHT_M
ON_DECK = 0.6  # client/projection.js: ON_DECK_M


def _dipping(doc: dict) -> dict:
    """The document with `dipping: true` on each of its whole lateens (stage 0L's key, which the
    engine's A1a reads), as tests/test_lateen_whole.py gives it."""
    for s in doc["sails"]:
        if s.get("class") == "lateen" and not s.get("cut_at_mast"):
            s["dipping"] = True
    return doc


def _mast_x_of(doc: dict, mast_id: str, z: float) -> float:
    """A mast's raked line's x at `z` above the deck, from the document."""
    mast = next(s for s in doc["spars"] if s["id"] == mast_id)
    return mast["x_m"] - math.tan(math.radians(mast.get("rake_deg", 0.0))) * z


def _with_a_cut(doc: dict, sid: str = LATEEN) -> dict:
    """The probe's whole lateen `sid` given its cut as tools/ships/lateen.py writes one, four
    corners [tack, throat, peak, clew] above the deck: its head the whole yard at CUT_DEG, slung a
    third of it from the car on its mast's raked line at the yard's height, the tack CUT_LUFF_M
    under the throat, the clew a metre over the deck a third of the yard abaft the slings."""
    sail = next(s for s in doc["sails"] if s["id"] == sid)
    yard = next(s for s in doc["spars"] if s["id"] == sail["yard"])
    length, height = yard["length_m"], yard["height_m"]
    sx = _mast_x_of(doc, yard["on"], height)
    run, rise = math.cos(math.radians(CUT_DEG)), math.sin(math.radians(CUT_DEG))
    car = [sx + length / 3.0 * run, height - length / 3.0 * rise]
    penne = [sx - 2.0 * length / 3.0 * run, height + 2.0 * length / 3.0 * rise]
    sail["corners_m"] = [[car[0], car[1] - CUT_LUFF_M], car, penne, [sx - length / 3.0, 1.0]]
    return doc


def lateen_by_the_wind(
    tack: str,
    sheet_deg: float = 25.0,
    state: SailState = SailState.SET,
    side: str | None = None,
    backed: bool = False,
    doc: dict | None = None,
) -> dict:
    """The tartane probe (or `doc`, rigged from it) with its great lateen's cut (`_with_a_cut`) and
    the key, on `tack`, its great lateen in `state` sheeted `sheet_deg` off the centreline, its yard
    on `side` of the mast (the lee of `tack` unless named), held aback where `backed`: the graph
    and the snapshot."""
    doc = doc if doc is not None else tartane_probe_doc()
    ship = ship_from_dict(_with_a_cut(_dipping(doc)), "tartane.yaml")
    sail = ship.sails[LATEEN]
    set_sheet_angle(ship, sail, math.radians(sheet_deg))
    sail.state = state
    sail.lug_side = side or ("larboard" if tack == "starboard" else "starboard")
    sail.backed = backed
    sign = 1.0 if tack == "starboard" else -1.0
    data = ship_state(ship, awa=math.radians(50.0) * sign, tack=tack)
    if sheet_deg == 0.0:  # unswung, below the trim's floor, as the settee's case serves it
        next(s for s in data["snap"]["sails"] if s["id"] == LATEEN)["sheet_angle"] = 0.0
    return data


LATEEN_FIGURES = """
    const sk = P.buildSkeleton(d.graph, d.snap);
    const id = d.lateen || 'main.lateen';
    const yid = (d.graph.sails.find(s => s.id === id).roles || {}).yard;
    const y = sk.spars[yid], m = y.parent;
    const pieces = sk.figures.filter(f => f.kind === 'sail' && f.id === id);
    return {
      car: y.a, penne: y.b, sling: y.centre, hoist: y.hoist, onDeck: !!y.onDeck,
      peaked: !!y.peaked, mx: m.xAt(y.centre[2]),
      axis: [m.xAt(y.centre[2] + 1) - m.xAt(y.centre[2]), 0, 1],
      yardFig: sk.figures.filter(f => f.kind === 'spar' && f.id === yid).map(f => f.pts)[0],
      pieces: pieces.map(f => f.piece || ''), state: pieces.length ? pieces[0].state : null,
      corners: pieces.length ? pieces[0].corners : null,
      path: [].concat(...pieces.map(f => P.flattenPath(f.path))),
      lines: sk.figures.filter(f => f.kind === 'line' && (f.of === id || f.of === yid))
        .map(f => ({id: f.id, cls: f.cls, pts: f.pts})),
    };
"""


def _cut_of(graph: dict, sid: str = LATEEN) -> tuple[list, float, float, float, float]:
    """The served cut [tack, throat, peak, clew] of `sid`, the deck, the lug's lee of its mast
    (LUG_LEE_OF_BEAM of the beam), its yard's length and its yard's height above the deck."""
    sail = next(s for s in graph["sails"] if s["id"] == sid)
    yard = next(s for s in graph["spars"] if s["id"] == sail["roles"]["yard"])
    hull = graph["hull"]
    across = LUG_LEE_OF_BEAM * hull["beam_m"]
    return sail["corners_m"], hull["deck_height_m"], across, yard["length_m"], yard["height_m"]


def _about_the_mast(q: list, sx: float, deck: float, sling: list, rake: float, turn: float) -> list:
    """A point `q` (fore and aft, height above the deck) of a whole lateen's cut, its slings at `sx`
    in it, swung by `turn` about its mast's raked line through its drawn slings, `rake` its run aft
    in a metre's rise (client/projection.js: `lateenCut` on the good hand, as `mastCut`)."""
    n = math.hypot(rake, 1.0)
    u = (rake / n, 0.0, 1.0 / n)
    r = (q[0] - sx, 0.0, deck + q[1] - sling[2])
    c, s = math.cos(turn), math.sin(turn)
    ur = sum(a * b for a, b in zip(u, r, strict=True))
    uxr = (u[1] * r[2] - u[2] * r[1], u[2] * r[0] - u[0] * r[2], u[0] * r[1] - u[1] * r[0])
    return [
        o + ri * c + xi * s + ui * ur * (1.0 - c)
        for o, ri, xi, ui in zip(sling, r, uxr, u, strict=True)
    ]


def _held_out(clew: list, sling: list, lee: float, below: float, a: float) -> list:
    """A whole lateen's clew swung on the good hand, held out to leeward with its sheet: off its
    slings' fore-and-aft plane by `below`, its distance below its head's line, times the sine of
    the sheet's angle `a`, where the swing leaves it short of that (`lateenCut`)."""
    short = below * math.sin(a) - lee * (clew[1] - sling[1])
    return [clew[0], clew[1] + lee * max(short, 0.0), clew[2]]


def _below_head(cut: list) -> float:
    """How far the clew of a cut [tack, throat, peak, clew] lies below its head's line, the throat
    to the peak, square to it (client/projection.js: `belowHead` in `lateenCut`)."""
    _tack, (tx, tz), (px, pz), (cx, cz) = cut
    hx, hz = px - tx, pz - tz
    return abs((cz - tz) * hx - (cx - tx) * hz) / math.hypot(hx, hz)


@needs_node
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_a_whole_lateen_lies_on_its_cut_slung_a_third_of_its_yard_from_the_car_on_its_mast(
    tmp_path, tack
):
    """V1: with its sheet at no angle a whole lateen lies on its file's cut, every corner where the
    file has it fore and aft and in height, a mast's half-diameter to the side its yard hangs on
    (`lug_side`, to leeward here); its yard drawn whole from its car to its penne along the head,
    slung a third of its length from the car where the head crosses the yard's height, on the
    mast's raked line; three-cornered, the tack a short luff under the throat; aloft, at its
    hoist. Before V1 it was drawn as a standing lug: its yard the head alone, slung a third along
    the head."""
    data = lateen_by_the_wind(tack, sheet_deg=0.0)
    got = run_js(tmp_path, data, LATEEN_FIGURES)
    cut, deck, across, length, height = _cut_of(data["graph"])
    lee = _lee(tack)
    drawn = [got["corners"][i] for i in (3, 0, 1, 2)]  # tack, throat, peak, clew
    for p, (x, z) in zip(drawn, cut, strict=True):
        assert p == pytest.approx([x, lee * across, deck + z], abs=1e-6)
    assert math.dist(drawn[0], drawn[1]) == pytest.approx(CUT_LUFF_M)
    sling = got["sling"]
    assert sling[0] == pytest.approx(got["mx"]) and sling[2] == pytest.approx(deck + height)
    assert sling[1] == pytest.approx(lee * across)
    assert math.dist(got["car"], sling) == pytest.approx(length / 3.0)
    assert math.dist(got["car"], got["penne"]) == pytest.approx(length)
    assert got["car"] == pytest.approx(drawn[1]) and got["penne"] == pytest.approx(drawn[2])
    assert got["yardFig"] == [pytest.approx(got["car"]), pytest.approx(got["penne"])]
    assert got["hoist"] == 1 and not got["onDeck"] and not got["peaked"]


@needs_node
@pytest.mark.parametrize("hand", ["good", "bad"])
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_a_whole_lateen_lies_to_leeward_on_either_hand_and_against_its_mast_on_the_bad(
    tmp_path, tack, hand
):
    """V1 (Design-Package90-Engine.md §2.3 item 1, A1a; Design-Ship-Tartane.md §10 item 1): set,
    the cut swung whole about its slings by its sheet's angle to the lee of the tack, each corner
    as high as the file has it and as far from the slings' upright as the file has it fore and
    aft; on the good hand its slings to leeward of the mast; on the bad hand, its yard on the
    weather side (`lug_side`), its slings a mast's half-diameter to windward and its cloth still to
    leeward, so that it lies against the mast. Package 90 (T-v4b, the owner's note of 2026-12-05):
    on the good hand the cut swings about its mast's raked line through its slings (the probe's
    5.2 degrees), as a course cut at the mast does, and its clew stands out further to leeward
    with its sheet, the cloth hinged on its yard, by its distance below the head's line times the
    sine of the sheet's angle (`_below_head`: the probe's 10.46 m, 4.42 m at 25 degrees), off its
    slings' fore-and-aft plane, where the swing leaves it short of that. As at de2e0da the good hand
    swung about the slings' upright, every corner as high as filed, and was the bad hand moved
    across by the mast's diameter; its clew stood 2.43 m from the middle line, now 4.60 m, and
    its peak 0.07 m lower than now. The bad hand is drawn as it was."""
    lee = _lee(tack)
    weather_name = tack
    data = lateen_by_the_wind(tack, side=weather_name if hand == "bad" else None)
    got = run_js(tmp_path, data, LATEEN_FIGURES)
    good = run_js(tmp_path, lateen_by_the_wind(tack), LATEEN_FIGURES)
    cut, deck, across, _length, _height = _cut_of(data["graph"])
    sling = got["sling"]
    assert sling[1] == pytest.approx((lee if hand == "good" else -lee) * across)
    drawn = [got["corners"][i] for i in (3, 0, 1, 2)]  # tack, throat, peak, clew
    sx = good["sling"][0]
    a = math.radians(25.0)
    assert _below_head(cut) == pytest.approx(10.46, abs=0.005)
    if hand == "good":
        rake = got["axis"][0] / got["axis"][2]
        for i, (p, q) in enumerate(zip(drawn, cut, strict=True)):
            want = _about_the_mast(q, sx, deck, sling, rake, -lee * a)
            if i == 3:  # the clew, out to leeward with its sheet
                want = _held_out(want, sling, lee, _below_head(cut), a)
            assert p == pytest.approx(want, abs=1e-6)
    else:  # about the slings' upright, every corner as high as filed
        for p, (x, z) in zip(drawn, cut, strict=True):
            swung = [sling[0] + (x - sx) * math.cos(a), sling[1] - lee * (x - sx) * math.sin(a)]
            assert p == pytest.approx([*swung, deck + z], abs=1e-6)
        peak = drawn[2]
        swung = math.degrees(math.atan2(abs(peak[1] - sling[1]), sling[0] - peak[0]))
        assert swung == pytest.approx(25.0, abs=1e-6)
    peak, clew = drawn[2], drawn[3]
    assert peak[1] * lee > 0.5 and clew[1] * lee > 0.5  # the cloth to leeward of the tack
    assert drawn[0][1] * lee < 0.0  # the tack to windward, before the mast
    assert sorted(got["pieces"]) == ["abaft", "forward"]  # cut at its mast for the painter


@needs_node
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_a_whole_lateen_held_aback_lies_to_windward_pressed_on_its_mast(tmp_path, tack):
    """V1, with A1d (Design-Package90-Engine.md §2.4.3): the wind come round ahead onto the side its
    cloth lies on holds a whole lateen aback there, against its mast; the game serves it `backed`,
    and it is drawn with its cloth to windward, its slings where its yard hangs; its sheet to its
    own side."""
    lee = _lee(tack)
    got = run_js(tmp_path, lateen_by_the_wind(tack, side=tack, backed=True), LATEEN_FIGURES)
    _cut, _deck, across, _length, _height = _cut_of(lateen_by_the_wind(tack)["graph"])
    assert got["sling"][1] == pytest.approx(-lee * across)
    peak, clew = got["corners"][1], got["corners"][2]
    assert peak[1] * lee < -0.5 and clew[1] * lee < -0.5
    (sheet,) = [ln["pts"] for ln in got["lines"] if ln["cls"] == "sheet"]
    assert sheet[1][1] * lee < 0.0


CLOTH_PIECES = """
    const sk = P.buildSkeleton(d.graph, d.snap);
    const y = sk.spars['main.lateen_yard'], m = y.parent;
    const pieces = sk.figures.filter(f => f.kind === 'sail' && f.id === 'main.lateen');
    return {sling: y.centre, mx: m.xAt(y.centre[2]),
            rake: m.xAt(y.centre[2] + 1) - m.xAt(y.centre[2]), corners: pieces[0].corners,
            pieces: pieces.map(f => P.flattenPath(f.path))};
"""


def lateen_with_its_clew(tack: str, ahead: float, sheet_deg: float = 25.0, **kw) -> dict:
    """`lateen_by_the_wind`, the probe's great lateen's clew put a metre over the deck `ahead` of
    its slings' upright in its cut (0: under them, as the tartane's great lateen's is, on deck at
    the foot of her upright main; 1.2 forward of them, as her bouffette's is)."""
    data = lateen_by_the_wind(tack, sheet_deg, **kw)
    sail = next(s for s in data["graph"]["sails"] if s["id"] == LATEEN)
    yard = next(s for s in data["graph"]["spars"] if s["id"] == sail["roles"]["yard"])
    _tack, (tx, tz), (px, pz), _clew = sail["corners_m"]
    sx = tx + (yard["height_m"] - tz) / (pz - tz) * (px - tx)  # the slings, on the head
    sail["corners_m"][3] = [sx + ahead, 1.0]
    return data


def _cross3(a: list, b: list) -> list:
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


@needs_node
@pytest.mark.parametrize("sheet_rad", [0.5, 1.3])
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_a_whole_lateens_clew_under_its_slings_goes_out_with_its_sheet_on_the_good_hand(
    tmp_path, tack, sheet_rad
):
    """Package 90 (T-v4b, the owner's note of 2026-12-05: on the good hand the great lateen
    "pinch[es] towards the mast at the center", where the mizen "appears correctly on both
    tacks"): the cause, its cut swung whole about its slings' upright, a clew under them on the
    swing's axis, so that it never went out with its sheet and the cloth converged on the mast's
    foot; and on a raked mast, the cloth forward of that upright below the slings swung to
    windward through the mast. The probe's clew put under its slings' upright: on the good hand
    the cut swings about the mast's raked line through its slings (5.2 degrees on the probe) and
    the clew stands out to leeward with its sheet, the cloth hinged on its yard, by its distance
    below the head's line times the sine of the sheet's angle; the mast's raked line runs beside the
    plane its tack, throat and peak swing in, to windward of it, and the clew lies to leeward of it.
    As at de2e0da the clew stood on the slings' upright a mast's half-diameter to leeward, in that
    plane, and the mast's line crossed the plane: 0.28 m to its lee at the deck at 0.5 rad, 0.83 m
    at 1.3, and to windward of it at the slings."""
    lee = _lee(tack)
    data = lateen_with_its_clew(tack, 0.0, math.degrees(sheet_rad))
    got = run_js(tmp_path, data, CLOTH_PIECES)
    sail = next(s for s in data["graph"]["sails"] if s["id"] == LATEEN)
    cut, deck = sail["corners_m"], data["graph"]["hull"]["deck_height_m"]
    sling = got["sling"]
    sx = cut[3][0]  # under the slings
    drawn = [got["corners"][i] for i in (3, 0, 1, 2)]  # tack, throat, peak, clew
    for i, (p, q) in enumerate(zip(drawn, cut, strict=True)):
        want = _about_the_mast(q, sx, deck, sling, got["rake"], -lee * sheet_rad)
        if i == 3:
            want = _held_out(want, sling, lee, _below_head(cut), sheet_rad)
        assert p == pytest.approx(want, abs=1e-6)
    held = _below_head(cut) * math.sin(sheet_rad)
    assert lee * (drawn[3][1] - sling[1]) == pytest.approx(held)  # out with its sheet
    # the plane of the swung tack, throat and peak, its normal to leeward
    t, h, k = drawn[:3]
    up_head = [b - a for a, b in zip(t, h, strict=True)]
    n = _cross3(up_head, [b - a for a, b in zip(t, k, strict=True)])
    if lee * n[1] < 0.0:
        n = [-ni for ni in n]
    size = math.hypot(*n)
    mast_foot = [got["mx"] + got["rake"] * (deck - sling[2]), 0.0, deck]
    mast_top = [got["mx"], 0.0, sling[2]]
    side = [
        sum(ni * (pi - ti) for ni, pi, ti in zip(n, p, t, strict=True)) / size
        for p in (mast_foot, mast_top, drawn[3])
    ]
    assert side[0] == pytest.approx(side[1], abs=1e-9) and side[0] < 0.0  # beside it, to windward
    assert side[2] > 0.0  # the clew to leeward of it


@needs_node
@pytest.mark.parametrize("held", ["bad hand", "aback"])
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_a_whole_lateens_clew_forward_of_its_mast_is_pressed_on_it_on_the_bad_hand(
    tmp_path, tack, held
):
    """Package 90 (T-v4b, the owner's note of 2026-12-05: the bouffette "still filled on the
    incorrect tack, rather than pressing against the mast"): a clew forward of its mast, swung
    whole with the cut, stood off the mast to leeward on the bad hand. The probe's clew put 1.2 m
    forward of its slings' upright (the bouffette's 1.20), forward of the raked mast at its height:
    on the bad hand it is held on the mast at its height, on the face its yard is on; every other
    corner where the swing puts it. Held aback it is not pressed: every corner where the swing puts
    it, as at de2e0da. As at de2e0da the bad hand's clew stood where the swing put it, 0.27 m
    forward of the mast's line at its height and 0.68 m to windward of the middle line, at 25
    degrees."""
    lee = _lee(tack)
    data = lateen_with_its_clew(tack, 1.2, side=tack, backed=held == "aback")
    got = run_js(tmp_path, data, CLOTH_PIECES)
    sail = next(s for s in data["graph"]["sails"] if s["id"] == LATEEN)
    cut, deck = sail["corners_m"], data["graph"]["hull"]["deck_height_m"]
    across = LUG_LEE_OF_BEAM * data["graph"]["hull"]["beam_m"]
    sling = got["sling"]
    assert sling[1] == pytest.approx(-lee * across)  # its yard to windward
    sx = cut[3][0] - 1.2
    cloth = lee if held == "bad hand" else -lee  # the side its cloth lies on
    a = math.radians(25.0)
    drawn = [got["corners"][i] for i in (3, 0, 1, 2)]  # tack, throat, peak, clew
    for i, (p, (x, z)) in enumerate(zip(drawn, cut, strict=True)):
        swung = [sling[0] + (x - sx) * math.cos(a), sling[1] - cloth * (x - sx) * math.sin(a)]
        if i == 3 and held == "bad hand":
            mast = got["mx"] + got["rake"] * (deck + z - sling[2])
            assert x > mast  # forward of the mast at its height
            swung = [mast, sling[1]]
        assert p == pytest.approx([*swung, deck + z], abs=1e-6)


@needs_node
@pytest.mark.parametrize("state", [SailState.IN_THE_GEAR, SailState.LOOSED])
@pytest.mark.parametrize("hand", ["good hand", "bad hand"])
def test_a_whole_lateens_clew_is_held_by_its_sheet_only_while_its_cloth_stands_on_it(
    tmp_path, hand, state
):
    """Package 90 (T-v4b, its reader's finding): its sheet holds a whole lateen's clew out to
    leeward on the good hand, and its mast holds one forward of it on the bad, while its cloth
    stands on its sheet; brailed up in its gear or loosed, the cloth hangs from its yard as cut, on
    its swing, its clew where the swing puts it, and in its gear its festoons as deep as cut. The
    probe's clew under its slings at 85 degrees on the good hand, and 1.2 m forward of them at 25
    on the bad (the two cases above, set). At a76311a the sheet held the clew in every state: in its
    gear on the good hand the probe's after festoon's clew 0.16, 0.39 and 0.51 m lower at 25, 45
    and 85 degrees, the tartane's great lateen's 0.56 m at 0.56 rad and 1.26 at 1.3."""
    tack = "starboard"
    lee = _lee(tack)
    good = hand == "good hand"
    sheet_deg = 85.0 if good else 25.0
    data = lateen_with_its_clew(
        tack, 0.0 if good else 1.2, sheet_deg, state=state, side=None if good else tack
    )
    got = run_js(tmp_path, data, CLOTH_PIECES)
    sail = next(s for s in data["graph"]["sails"] if s["id"] == LATEEN)
    cut, deck = sail["corners_m"], data["graph"]["hull"]["deck_height_m"]
    sling, a = got["sling"], math.radians(sheet_deg)
    sx = cut[3][0] - (0.0 if good else 1.2)
    clew = got["corners"][2]
    if good:
        want = _about_the_mast(cut[3], sx, deck, sling, got["rake"], -lee * a)
        assert lee * (clew[1] - sling[1]) < _below_head(cut) * math.sin(a) - 1.0  # not held out
    else:
        x, z = cut[3]
        want = [
            sling[0] + (x - sx) * math.cos(a),
            sling[1] - lee * (x - sx) * math.sin(a),
            deck + z,
        ]
        mast = got["mx"] + got["rake"] * (deck + z - sling[2])
        assert x > mast and abs(clew[0] - mast) > 0.1  # forward of its mast, not held on it
    assert clew == pytest.approx(want, abs=1e-6)


@needs_node
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_a_whole_lateen_is_brailed_and_furled_aloft_under_its_yard(tmp_path, tack):
    """V1 (Design-Ship-Tartane.md §5.4 item 7): a whole lateen's yard is never lowered, as a lug's
    is: in its gear the sail is brailed up under its yard aloft, its festoons straight down by the
    gear's share of its depth square to the yard, its sheet from the clew in the after festoon;
    furled, a bundle along its head aloft, no sheet drawn; the yard where it stands set. Before V1
    it lay on deck with its yard in either, as a lowered lug. Its depth is its clew's below its head
    as cut, which its swing keeps (T-v4b: the set clew stands out on its sheet, the brailed one
    does not; at f5f37eb this case took the set clew's, then the same)."""
    data = lateen_by_the_wind(tack)
    set_ = run_js(tmp_path, data, LATEEN_FIGURES)
    gear = run_js(tmp_path, lateen_by_the_wind(tack, state=SailState.IN_THE_GEAR), LATEEN_FIGURES)
    furled = run_js(tmp_path, lateen_by_the_wind(tack, state=SailState.FURLED), LATEEN_FIGURES)
    for got in (gear, furled):
        assert got["car"] == pytest.approx(set_["car"])
        assert got["penne"] == pytest.approx(set_["penne"])
        assert got["hoist"] == 1 and not got["onDeck"]
    throat, peak = set_["corners"][0], set_["corners"][1]
    cut = next(s for s in data["graph"]["sails"] if s["id"] == LATEEN)["corners_m"]
    (hx, hz), (cx, cz) = ([q[k] - cut[1][k] for k in (0, 1)] for q in (cut[2], cut[3]))
    deep = abs(hx * cz - hz * cx) / math.hypot(hx, hz)
    hang = GEAR_DEPTH * deep
    for p in gear["path"]:
        assert _off_the_segment(p, throat, peak) <= hang * 1.6 + 1e-6
        assert p[2] >= min(throat[2], peak[2]) - hang * 1.6 - 1e-6
    (sheet,) = [ln["pts"] for ln in gear["lines"] if ln["cls"] == "sheet"]
    along = [a + 2.0 / 3.0 * (b - a) for a, b in zip(throat, peak, strict=True)]
    assert sheet[0] == pytest.approx([along[0], along[1], along[2] - hang])
    assert max(_off_the_segment(p, throat, peak) for p in furled["path"]) <= 0.3 + 1e-6
    assert not [ln for ln in furled["lines"] if ln["cls"] == "sheet"]


@needs_node
@pytest.mark.parametrize("state", [SailState.SET, SailState.IN_THE_GEAR])
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_a_whole_lateens_sheet_comes_down_to_the_side_its_cloth_lies_on(tmp_path, tack, state):
    """V1: a whole lateen's one sheet, hauled aft and to leeward (Lescallier 1791 p. 379), from its
    clew to her drawn rail on the side its cloth lies on, two metres abaft the clew, as any single
    sheet of a sail with no yard below (`lead_x`'s rule); a standing lug's comes down a metre
    abaft, as the whole lateen's did before V1 (Report-Package90-Tartane.md §10 (c), her four
    cases on the rail)."""
    data = lateen_by_the_wind(tack, state=state)
    got = run_js(tmp_path, data, LATEEN_FIGURES)
    (sheet,) = [ln["pts"] for ln in got["lines"] if ln["cls"] == "sheet"]
    clew, end = sheet
    assert end == pytest.approx(rail_end(data["graph"]["hull"], clew[0] - 2.0, _lee(tack)))


@needs_node
@pytest.mark.parametrize("facing_deg", [0.0, 45.0, 90.0, 150.0, 225.0, 270.0])
def test_the_frame_holds_the_whole_lateen_across_states(tmp_path, facing_deg):
    """The fixed scale (spec M3 §9 item 14): every point of the whole lateen, its yard and its lines
    lies within the frame alone, upright or heeled, on either tack, at any sheet, on either hand,
    held aback, set, brailed up, furled or peaked up its mast to be shifted; and the view's bounds
    are the same in each. Before V1 the frame took a lateen yard braced as a square yard at the
    fixed tilt, and the tartane's great yard's penne stood 0.15 m over it, dressed
    (Report-Package90-Tartane.md §10 (c))."""
    states = {
        f"{tack}-{sheet}-{state.value}": lateen_by_the_wind(tack, sheet, state)
        for tack in ("starboard", "larboard")
        for sheet in (8.0, 45.0, 85.0)
        for state in (SailState.SET, SailState.IN_THE_GEAR, SailState.FURLED)
    }
    for tack in ("starboard", "larboard"):
        states[f"{tack}-bad"] = lateen_by_the_wind(tack, side=tack)
        states[f"{tack}-aback"] = lateen_by_the_wind(tack, side=tack, backed=True)
        states[f"{tack}-shifting"] = _shifting(
            lateen_by_the_wind(tack, state=SailState.IN_THE_GEAR, side=tack)
        )
    _the_frame_holds_the_great_lateen(_great_lateen_in_the_frame(tmp_path, states, facing_deg))


@needs_node
def test_the_frame_reaches_about_the_whole_lateen_no_farther_than_it_goes(tmp_path):
    """Package 90 (T-v4b, its reader's finding): the frame takes the whole lateen's reach about its
    slings as far as it goes, its clew held out by its sheet swung any way, and no farther, so that
    the view is not drawn smaller than it need be: within a mast's half-diameter and the last five
    degrees of the swing of the farthest the probe's sail and yard are drawn from their slings, at
    8 to 85 degrees on either tack and hand (10.42 m; its reach 10.66). At a76311a the clew's hold
    was added to its swing's reach, not taken with it: 17.53 m; at f5f37eb, 9.41 against 9.24."""
    body = """
        const out = [];
        Object.keys(d).forEach(k => {
          const sk = P.buildSkeleton(d[k].graph, d[k].snap);
          const y = sk.spars['main.lateen_yard'], at = y.pivot || y.centre;
          let far = 0;
          const ours = f => f.id === 'main.lateen' || f.id === 'main.lateen_yard';
          sk.figures.filter(ours).forEach(f => {
            (f.path ? P.flattenPath(f.path) : f.pts).forEach(p => {
              far = Math.max(far, Math.hypot(p[0] - at[0], p[1] - at[1]));
            });
          });
          out.push([y.reach, far]);
        });
        return out;
    """
    states = {
        f"{tack}-{sheet}-{side}": lateen_by_the_wind(tack, sheet, side=side)
        for tack in ("starboard", "larboard")
        for sheet in (8.0, 25.0, 45.0, 65.0, 85.0)
        for side in (None, tack)
    }
    got = run_js(tmp_path, states, body)
    reach = {r for r, _far in got}
    assert len(reach) == 1  # the frame's, whatever the state
    far = max(f for _r, f in got)
    beam = states["starboard-8.0-None"]["graph"]["hull"]["beam_m"]
    assert far < reach.pop() < far + LUG_LEE_OF_BEAM * beam + 0.1


# A lateen yard's foot and her bulwark (carried fault 246, item 1): each whole lateen's yard swung
# from hauled flat to square off, a degree at a time, on either hand.
YARD_OVER_RAIL_M = 0.15  # the least a yard stands over her rail where it crosses it
FOOT_BY_ITS_SWING = 1.3  # the most its foot moves in a degree, in degrees of its arm: 1.16
TACK_UNDER_RAIL_M = 1.1  # the lowest its sail's tack hangs under her rail outside it: 1.81 before
LATEENS_SWUNG = """
  const at = (rows, col, x) => {
    const s = rows.slice().sort((a, b) => a[0] - b[0]);
    if (x <= s[0][0]) return s[0][col];
    for (let i = 0; i + 1 < s.length; i++) {
      if (x > s[i + 1][0]) continue;
      const t = (x - s[i][0]) / ((s[i + 1][0] - s[i][0]) || 1);
      return s[i][col] + t * (s[i + 1][col] - s[i][col]);
    }
    return s[s.length - 1][col];
  };
  return d.map(({ graph, snap, sails, to }) => {
    const { rail_m: rail, breadth_m: breadth } = graph.hull.profile, out = {};
    for (const [sid, yard] of sails) for (const hand of ['larboard', 'starboard']) {
      const row = out[yard + ' ' + hand] =
        { least: null, at: null, step: 0, arm: 0, far: -1e9, bent: 0, tack: null };
      let last = null;
      for (let deg = 0; deg <= 90; deg++) {
        const its = snap.sails.find(s => s.id === sid);
        its.sheet_angle = deg * Math.PI / 180;
        its.lug_side = hand;
        snap.wind.apparent_angle = to * Math.min(deg + 25, 170) * Math.PI / 180;
        const sk = P.buildSkeleton(graph, snap), y = sk.spars[yard], s = y.pivot || y.centre;
        const ends = sk.figures.find(f => f.kind === 'spar' && f.id === yard).pts;
        const [foot, peak] = ends[0][2] < ends[1][2] ? ends : [ends[1], ends[0]];
        if (last) row.step = Math.max(row.step, Math.hypot(...foot.map((c, i) => c - last[i])));
        last = foot;
        for (const e of [foot, peak]) {
          row.far = Math.max(row.far, Math.hypot(e[0] - s[0], e[1] - s[1]) - y.reach);
        }
        // whole and straight, slung a third of its length from its foot
        const third = foot.map((c, i) => c + (peak[i] - c) / 3 - s[i]);
        const long = graph.spars.find(p => p.id === yard).length_m;
        const len = Math.hypot(...foot.map((c, i) => peak[i] - c));
        row.bent = Math.max(row.bent, Math.hypot(...third), Math.abs(len - long));
        row.arm = Math.max(row.arm, Math.hypot(...foot.map((c, i) => c - s[i])));
        const tack = sk.figures.find(f => f.kind === 'sail' && f.id === sid).corners[3];
        if (Math.abs(tack[1]) >= at(breadth, 2, tack[0])) {
          row.tack = Math.min(row.tack === null ? 1e9 : row.tack, tack[2] - at(rail, 1, tack[0]));
        }
        // down the yard from its slings to its foot: over her rail as it comes to it
        for (let k = 0; k <= 400; k++) {
          const q = foot.map((c, i) => s[i] + (c - s[i]) * k / 400);
          if (Math.abs(q[1]) < at(breadth, 2, q[0])) continue;
          const over = q[2] - at(rail, 1, q[0]);
          if (row.least === null || over < row.least) [row.least, row.at] = [over, deg];
          break;
        }
      }
    }
    return out;
  });
"""


@needs_node
def test_a_lateen_yard_swings_over_her_rail_and_not_through_her_bulwark(tmp_path):
    """Carried fault 246, item 1: the xebecs' mizen yard's foot stands inside a rail higher than it
    is, as she was built, and swung out with its sheet it went through her after bulwark, up to
    0.95 m under the rail on the good hand and 0.61 m on the bad. On every committed ship with a
    whole lateen, on either tack and hand and at every degree of its sheet, its yard is over her
    rail where it comes to it, whole and slung where it was; its foot goes there by degrees, with
    no jump; its sail's tack comes up with it; and the fixed frame reaches as far as the yard does.
    Her rail and her breadth at it are read from her file's own profile."""
    posed, names = [], []
    for fname in EVERY_SHIP:
        ship = make_ship(fname)
        lateens: dict[str, str] = {}  # each yard's own sail, the first her file sets on it
        for s in ship_state(ship)["graph"]["sails"]:
            if s.get("class") == "lateen" and s.get("dipping") and not s.get("cut_at_mast"):
                lateens.setdefault(s["roles"]["yard"], s["id"])
        if not lateens:
            continue
        for sail in ship.sails.values():
            sail.state = SailState.SET if sail.id in lateens.values() else SailState.UNBENT
        for tack, to in (("starboard", 1), ("larboard", -1)):
            data = ship_state(ship, tack=tack)
            posed.append({**data, "to": to, "sails": [(s, yard) for yard, s in lateens.items()]})
            names.append(f"{Path(fname).stem} on the {tack} tack")
    got = dict(zip(names, run_js(tmp_path, posed, LATEENS_SWUNG), strict=True))
    over = {
        (name, swing): (round(row["least"], 3), row["at"])
        for name, rows in got.items()
        for swing, row in rows.items()
        if row["least"] is not None
    }
    print(f"\neach yard that comes to her rail, over it at the least, and at what sheet: {over}")
    mizen = [k for k in over if k[0].startswith("xebec") and k[1].startswith("mizzen")]
    assert len(mizen) == 4  # hers comes to her rail on either tack and hand
    for name, rows in got.items():
        for swing, row in rows.items():
            assert row["least"] is None or row["least"] > YARD_OVER_RAIL_M, (name, swing, row)
            swung = row["step"] / (row["arm"] * math.radians(1.0))
            assert swung < FOOT_BY_ITS_SWING, (name, swing, row)
            assert row["far"] < 1e-6, (name, swing, row)
            assert row["bent"] < 1e-6, (name, swing, row)
            assert row["tack"] is None or row["tack"] > -TACK_UNDER_RAIL_M, (name, swing, row)


def _great_lateen_in_the_frame(tmp_path, states: dict, facing_deg: float) -> dict:
    """Each state's views at `facing_deg` and HEELS: the frame's box, how far the great lateen's
    points (its sail, its yard and its lines) stand outside it at most and how many there are, the
    view's bounds, and the great yard's penne projected."""
    body = f"""
        const f = {math.radians(facing_deg)};
        const ours = g => [g.id, g.of].some(i => i === 'main.lateen_yard' || i === 'main.lateen');
        const out = {{}};
        Object.keys(d).forEach(k => {{
          const sk = P.buildSkeleton(d[k].graph, d[k].snap);
          out[k] = {json.dumps(HEELS)}.map(h => {{
            const proj = P.makeProjector(f, h);
            const fr = sk.frame.map(proj);
            const xs = fr.map(p => p.x), ys = fr.map(p => p.y);
            const box = {{minX: Math.min(...xs), maxX: Math.max(...xs),
                          minY: Math.min(...ys), maxY: Math.max(...ys)}};
            let over = -1e9, n = 0;
            sk.figures.filter(ours).forEach(g => {{
              (g.path ? P.flattenPath(g.path) : g.pts).map(proj).forEach(q => {{
                over = Math.max(over, box.minX - q.x, q.x - box.maxX, box.minY - q.y,
                                q.y - box.maxY);
                n += 1;
              }});
            }});
            return {{frame: box, over: over, n: n, bounds: P.project(sk, f, h).bounds,
                     penne: proj(sk.spars['main.lateen_yard'].b),
                     peaked: !!sk.spars['main.lateen_yard'].peaked}};
          }});
        }});
        return out;
    """
    return run_js(tmp_path, states, body)


def _the_frame_holds_the_great_lateen(got: dict) -> None:
    """In every state and view the great lateen lies within the frame alone, and the frame and the
    view's bounds are the first state's."""
    first = got[next(iter(got))]
    for name, views in got.items():
        for heel, view, same in zip(HEELS, views, first, strict=True):
            assert view["n"] > 4 and view["over"] <= 1e-6, (name, heel, view["over"])
            for k in ("minX", "maxX", "minY", "maxY"):
                assert view["frame"][k] == pytest.approx(same["frame"][k], abs=1e-6), (name, k)
                assert view["bounds"][k] == pytest.approx(same["bounds"][k], abs=1e-6), (name, k)


def _main_a_pole(doc: dict) -> dict:
    """The tartane probe's main struck to its lower mast, a pole short of her great yard peaked,
    as on her own files: its topmast and topgallant mast taken out with the topsail and its yard,
    and the jibs, whose stay is set up at the topmast's head; with every line of them and their
    places in the groups, the aliases and the sail room. Her main's head stands 17.0 m over her
    water, her great yard's penne peaked 21.52 m; as rigged her masts stand to 25.1 m."""
    struck = {"main.topmast", "main.topgallant_mast", "topsail.yard", "topsail", "jib", "storm_jib"}
    doc["spars"] = [s for s in doc["spars"] if s["id"] not in struck]
    doc["sails"] = [s for s in doc["sails"] if s["id"] not in struck]
    gone = struck | {ln["id"] for ln in doc["lines"] if ln["of"] in struck}
    doc["lines"] = [ln for ln in doc["lines"] if ln["id"] not in gone]
    groups = {name: [m for m in held if m not in gone] for name, held in doc["groups"].items()}
    gone |= {name for name, kept in groups.items() if not kept}
    doc["groups"] = {name: kept for name, kept in groups.items() if kept}
    doc["aliases"] = {alias: to for alias, to in doc["aliases"].items() if to not in gone}
    room = doc["crew"]["stores"]["sails"]
    doc["crew"]["stores"]["sails"] = [s for s in room if s["kind"] not in gone]
    return doc


def _shifting(data: dict) -> dict:
    """The state with the great lateen's shift by itself in hand (`change_lateen`), its sail
    served `shifting` as the game serves it in the shift (since the engine's served step; V1 read
    the evolution alone)."""
    data["snap"]["evolutions_in_progress"] = [
        {"id": "change_lateen", "subject": LATEEN, "step": "shift", "waiting": False}
    ]
    next(s for s in data["snap"]["sails"] if s["id"] == LATEEN)["shifting"] = True
    return data


@needs_node
@pytest.mark.parametrize("facing_deg", [0.0, 90.0, 150.0, 270.0])
def test_the_frame_holds_the_peaked_yard_over_masts_short_of_it(tmp_path, facing_deg):
    """The fixed scale with her masts short of her great yard peaked, as on the tartane's own
    files, whose frame's top abeam is 26.72 m with the yard peaked in it and 19.23 m without (the
    reader's measure, nudge 93): the frame takes the yard peaked up its mast (`framePts`), so the
    peak lies within it, it sets the frame's top, and the view's bounds are the same while the yard
    is shifted as in every other state. On the probe as rigged her topgallant mast's head stood
    over the peak and hid the need: with the peak left out of the frame every case passed. Her main
    struck to a pole (`_main_a_pole`), the frame's top is 21.52 m with the peak and 17.0 m
    without."""
    states = {
        f"{tack}-{state.value}": lateen_by_the_wind(
            tack, state=state, doc=_main_a_pole(tartane_probe_doc())
        )
        for tack in ("starboard", "larboard")
        for state in (SailState.SET, SailState.IN_THE_GEAR, SailState.FURLED)
    }
    for tack in ("starboard", "larboard"):
        states[f"{tack}-shifting"] = _shifting(
            lateen_by_the_wind(
                tack, state=SailState.IN_THE_GEAR, side=tack, doc=_main_a_pole(tartane_probe_doc())
            )
        )
    got = _great_lateen_in_the_frame(tmp_path, states, facing_deg)
    _the_frame_holds_the_great_lateen(got)
    for tack in ("starboard", "larboard"):
        upright = got[f"{tack}-shifting"][0]
        assert upright["peaked"]
        assert upright["penne"]["y"] == pytest.approx(upright["frame"]["minY"], abs=1e-6)
        assert -upright["frame"]["minY"] == pytest.approx(21.52, abs=0.01)


SLUNG_LOW_M = 5.0  # the probe's great yard slung lower, so that peaked its car would be under deck


@needs_node
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_a_peaked_yard_slung_low_is_raised_to_keep_its_car_over_the_deck(tmp_path, tack):
    """V1's peaked pose (judgement): the great yard peaked up its mast to be shifted is slung where
    it was and raised up the mast's raked line only as far as keeps its car ON_DECK over the deck.
    On the tartane's own files her great yard is raised 0.41 m so (the reader's measure, nudge 93);
    on the probe as rigged, slung 10 m over its deck, its car stood 4.69 m over the deck and the
    raising was never reached. Slung at SLUNG_LOW_M, peaked where it was slung its car would stand
    under the deck: it is raised to stand ON_DECK over it, and no higher."""
    doc = tartane_probe_doc()
    next(s for s in doc["spars"] if s["id"] == LATEEN_YARD)["height_m"] = SLUNG_LOW_M
    data = _shifting(lateen_by_the_wind(tack, state=SailState.IN_THE_GEAR, side=tack, doc=doc))
    _cut, deck, across, length, height = _cut_of(data["graph"])
    assert height == SLUNG_LOW_M
    got = run_js(tmp_path, data, LATEEN_FIGURES)
    assert got["peaked"]
    axis = got["axis"]
    up = axis[2] / math.hypot(*axis)
    assert height - up * length / 3.0 < 0.0  # slung where it was, its car under the deck
    _peaked_up_its_mast(got, deck, across, length)
    assert got["car"][2] == pytest.approx(deck + ON_DECK)


def _peaked_up_its_mast(got: dict, deck: float, across: float, length: float) -> None:
    """The yard peaked up to be shifted round its mast: its whole length up the mast's raked line,
    a mast's half-diameter abaft the mast on the middle line, its car at least ON_DECK over the
    deck; the sail a bundle along it; its sheet not drawn."""
    car, penne = got["car"], got["penne"]
    assert math.dist(car, penne) == pytest.approx(length)
    axis = got["axis"]
    up = [b - a for a, b in zip(car, penne, strict=True)]
    assert up[0] / up[2] == pytest.approx(axis[0] / axis[2]) and up[1] == pytest.approx(0.0)
    assert got["sling"][0] == pytest.approx(got["mx"] - across) and got["sling"][1] == 0.0
    assert car[2] >= deck + ON_DECK - 1e-6
    assert max(_off_the_segment(p, car, penne) for p in got["path"]) <= 0.35 + 1e-6
    assert got["pieces"] == [""]
    assert not [ln for ln in got["lines"] if ln["cls"] == "sheet"]


@needs_node
def test_a_whole_lateen_shifted_by_itself_is_peaked_up_its_mast_as_the_game_serves_it(tmp_path):
    """V1 (Design-Package90-Engine.md §2.3 item 2; A1a's `shift the mainsail`): the game serves the
    shift by itself as `change_lateen` in hand on the sail, the sail in its gear, the yard on its
    old side until it is done. While it is in hand the yard is drawn peaked up its mast, its car
    passed round abaft it (the lead's ruling); the other lateens as they lie; done, the yard set on
    the new lee. On the xebec probe as filed, whose lateens have no cut (`lateenCorners`)."""
    path = write_ship(_dipping(xebec_probe_doc()), tmp_path, "xebec")
    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=15.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=292.5,
        ship_speed_kn=5.0,
    )
    world = make_world(7, str(path), scenario)
    world.submit("set plain sail")
    world.run(240)
    main = world.ship.sails[LATEEN]
    assert main.is_set and main.lug_side == "larboard" and world.ship.dyn.tack == "starboard"
    main.lug_side = "starboard"  # on the weather side, as a tack that leaves the lateens leaves it
    reply = world.submit("shift the mainsail")
    assert reply.kind == "order.accepted", reply.text
    world.run(2)

    def served() -> dict:
        return {
            "graph": queries.ship_graph(world.ship),
            "snap": queries.snapshot(world),
            "lateen": LATEEN,
        }

    during = served()
    assert [e["id"] for e in during["snap"]["evolutions_in_progress"]] == ["change_lateen"]
    _cut, deck, across, length, _height = _cut_of_yard(during["graph"])
    got = run_js(tmp_path, during, LATEEN_FIGURES)
    assert got["peaked"] and got["state"] == "in_the_gear"
    _peaked_up_its_mast(got, deck, across, length)
    fore = run_js(tmp_path, {**during, "lateen": "fore.lateen"}, LATEEN_FIGURES)
    assert not fore["peaked"] and fore["state"] == "set"
    for _ in range(900):
        world.tick()
        if main.is_set:
            break
    assert main.is_set and main.lug_side == "larboard"
    after = run_js(tmp_path, served(), LATEEN_FIGURES)
    assert not after["peaked"] and after["sling"][1] == pytest.approx(-across)
    assert after["corners"][1][1] < -0.5  # the peak to leeward, to larboard


def _cut_of_yard(graph: dict, sid: str = LATEEN) -> tuple[None, float, float, float, float]:
    """`_cut_of` for a whole lateen filed with no cut: the deck, the lug's lee of its mast, its
    yard's length and height."""
    sail = next(s for s in graph["sails"] if s["id"] == sid)
    yard = next(s for s in graph["spars"] if s["id"] == sail["roles"]["yard"])
    hull = graph["hull"]
    across = LUG_LEE_OF_BEAM * hull["beam_m"]
    return None, hull["deck_height_m"], across, yard["length_m"], yard["height_m"]


@needs_node
@pytest.mark.parametrize("sid", ["fore.lateen", "main.lateen", "mizzen.lateen"])
def test_a_whole_lateen_with_no_cut_is_cut_from_its_yard_and_its_area(tmp_path, sid):
    """V1 (`lateenCorners`, judgement): a whole lateen whose file gives no cut, as the engine's
    probes', is cut from its yard: the head the whole yard at the lateen yard's tilt, its penne aft
    and up, slung a third of it from the car on its mast's raked line at the yard's height; the
    tack at the car; the clew a loose foot's height over the deck, as far aft as gives it its area
    and no farther than the penne. Before V1 its yard was braced as a square yard at that tilt and
    the sail hung four-sided under it."""
    ship = ship_from_dict(_dipping(xebec_probe_doc()), "xebec.yaml")
    ship.sails[sid].state = SailState.SET
    ship.sails[sid].lug_side = "larboard"
    data = {**ship_state(ship, awa=math.radians(50.0), tack="starboard"), "lateen": sid}
    next(s for s in data["snap"]["sails"] if s["id"] == sid)["sheet_angle"] = 0.0  # unswung
    got = run_js(tmp_path, data, LATEEN_FIGURES)
    _none, deck, across, length, height = _cut_of_yard(data["graph"], sid)
    car, penne, sling = got["car"], got["penne"], got["sling"]
    assert sling == pytest.approx([got["mx"], -across, deck + height])
    assert math.dist(car, sling) == pytest.approx(length / 3.0)
    assert math.dist(car, penne) == pytest.approx(length)
    assert math.atan2(penne[2] - car[2], car[0] - penne[0]) == pytest.approx(LATEEN_TILT)
    throat, peak, clew, tack_at = got["corners"]
    assert tack_at == pytest.approx(car) and throat == pytest.approx(car)
    assert peak == pytest.approx(penne)
    assert clew[2] == pytest.approx(deck + LOOSE_FOOT_M)
    sail = next(s for s in data["graph"]["sails"] if s["id"] == sid)
    run, rise = penne[0] - car[0], penne[2] - car[2]
    area = 0.5 * abs(run * (clew[2] - car[2]) - rise * (clew[0] - car[0]))
    assert clew[0] == pytest.approx(penne[0]) or area == pytest.approx(sail["area_m2"])
    assert penne[0] - 1e-6 <= clew[0] <= car[0] + 1e-6


# ---------------------------------------------------------------------------
# Package 90 (V2; docs/design/Plan-Package90.md §6, Design-Ship-Polacre.md §13, Design-Ship-
# Tartane.md §10 item 3): the pole mast drawn as the one stick it is filed, its upper yards drawn
# down on the yard below while their sails are lowered (A6's `take_in_pole` and `furl_pole`), and a
# square sail over a yard that does not stand (on deck with its flying sail: the tartane's topsail
# over her tréou's yard in her plain sail, Report-Package90-Tartane.md §14.2) hung from its own
# yard, loose-footed along it. On the smack, the one committed pole; the smack with her square sail
# set flying, the tartane's case on a committed file's figures; and the polacre probe with a small
# square topsail over her lateen mizen (her design's, carried by the owner's word of 2026-11-19)
# ---------------------------------------------------------------------------

POLE_TOPSAIL = "topsail"
POLE_TOPSAIL_YARD = "topsail.yard"
YARD_BELOW = "square_sail.yard"
YARD_ON_CAP = 0.3  # client/projection.js: YARD_ON_CAP_M
SPREAD_OF_YARD = 0.9  # client/projection.js: HEAD_SPREAD, a sail with no yard below
MIZEN_TOPSAIL = "mizzen.topsail"
MIZEN_TOPSAIL_YARD = "mizzen.topsail.yard"
MIZEN_TOPSAIL_M2 = 15.0


def smack_flying_doc() -> dict:
    """The smack's file with her square sail set flying (its reef band taken out, as a flying sail
    has none): her topsail then stands over a yard sent down on deck with its sail while that sail
    is furled, the tartane's topsail over her tréou's yard."""
    doc = yaml.safe_load((ROOT / SMACK).read_text())
    sail = next(s for s in doc["sails"] if s["id"] == "square_sail")
    sail["flying"], sail["reef_bands"] = True, 0
    return doc


def polacre_with_mizen_topsail_doc() -> dict:
    """The polacre probe with the key and a small square topsail over her lateen mizen, its yard
    crossed on the mizen's own head with no topmast stepped (Design-Ship-Polacre.md §4.4a, the
    owner's "Carry it"): a pole by the parts, the sail's foot clear above the lateen's yard, no
    braced yard below it; its lines as the smack's topsail's."""
    doc = _dipping(polacre_probe_doc())
    deck = doc["hull"]["deck_height_m"]
    yard = {
        "id": MIZEN_TOPSAIL_YARD,
        "class": "yard",
        "on": "mizzen.mast",
        "length_m": 6.0,
        "height_m": 10.5,
        "brace_limit_deg": 60,
        "rating_kn": 10.0,
    }
    depth = MIZEN_TOPSAIL_M2 / (SPREAD_OF_YARD * yard["length_m"])
    sail = {
        "id": MIZEN_TOPSAIL,
        "class": "square",
        "yard": MIZEN_TOPSAIL_YARD,
        "area_m2": MIZEN_TOPSAIL_M2,
        "reef_bands": 0,
        "x_m": -11.0,
        "centre_height_m": deck + yard["height_m"] - depth / 2.0,
        "canvas_no": 8,
    }
    smack = yaml.safe_load((ROOT / SMACK).read_text())
    lines = []
    for ln in smack["lines"]:
        if ln.get("of") in (POLE_TOPSAIL, POLE_TOPSAIL_YARD):
            new = dict(ln)
            new["of"] = MIZEN_TOPSAIL if ln["of"] == POLE_TOPSAIL else MIZEN_TOPSAIL_YARD
            new["id"] = "mizzen." + ln["id"]
            lines.append(new)
    doc["spars"].append(yard)
    doc["sails"].append(sail)
    doc["lines"] += lines
    return doc


POLE_FIGURES = """
    const sk = P.buildSkeleton(d.graph, d.snap);
    const out = {spars: {}, sails: {}, lines: {}, poles: []};
    Object.keys(sk.spars).forEach(id => {
      const r = sk.spars[id];
      if (r.onPole) out.poles.push(id);
      out.spars[id] = {a: r.a, b: r.b, centre: r.centre || null, hoist: r.hoist,
                       onDeck: !!r.onDeck, half: r.half || null, arm: r.arm || null,
                       cls: r.cls, parent: r.parent ? r.parent.id : null};
    });
    sk.figures.filter(f => f.kind === 'sail').forEach(f => {
      out.sails[f.id] = {corners: f.corners, state: f.state};
    });
    sk.figures.filter(f => f.kind === 'line').forEach(f => {
      (out.lines[f.of] = out.lines[f.of] || []).push({id: f.id, cls: f.cls, pts: f.pts});
    });
    out.masts = sk.figures.filter(f => f.kind === 'spar' && f.cls === 'mast')
      .map(f => ({id: f.id, pts: f.pts, piece: f.piece || ''}));
    return out;
"""


def _pole_state(ship, states: dict, tack: str = "larboard", steps: dict | None = None) -> dict:
    """`ship` with each sail of `states` in its state, its yards square, by the wind on `tack`;
    each sail of `steps` at that step of its work in hand, as the snapshot serves it."""
    for sid, state in states.items():
        ship.sails[sid].state = state
    sign = 1.0 if tack == "starboard" else -1.0
    data = ship_state(ship, awa=math.radians(60.0) * sign, tack=tack)
    data["snap"]["evolutions_in_progress"] = [
        {"id": "take_in_pole", "subject": sid, "step": step, "waiting": False}
        for sid, step in (steps or {}).items()
    ]
    return data


def ship_poles(ship) -> list[str]:
    """The yards the engine takes on a pole (`Ship.on_pole`), by the file's order."""
    return [sp.id for sp in ship.spars.values() if ship.on_pole(sp)]


# The polacre's mizen topsail cut deep (V3's hash: the engine's served step's foot at the deck),
# its centre 9.5 m over her water: its foot by the deck's datum 5.5 m over her deck, under her
# lateen's yard at 7.0, so no pole; by the old arithmetic, the centre over the water set against
# the yard over the deck, 8.5 m, over it
DEEP_MIZEN_TOPSAIL_CENTRE_M = 9.5


@needs_node
@pytest.mark.parametrize(
    "case",
    ["file", "smack-flying", "polacre-mizen-topsail", "polacre-mizen-topsail-deep"],
    ids=["files", "flying", "mizen", "mizen-deep"],
)
def test_the_yards_drawn_on_a_pole_are_those_the_engine_hands_from_the_yard_below(tmp_path, case):
    """V2 keyed as A6 (`Ship.on_pole`, read from the parts as filed with no key): on every committed
    file and on the two rigs of this section, the yards the drawing takes on a pole are exactly
    those the engine takes in and furls from the yard below. The smack's and the two tartanes'
    topsail yards are the committed ones; the polacre's mizen topsail's, over a lateen with no
    braced yard below, by A5's reading of the lateen's yard as its level below. Cut deep, its foot
    under that yard by the deck's datum, the engine's since its served step (`_square_foot_m`), it
    is on none, and the drawing follows: old, its foot reckoned with the centre over the water, on
    a pole."""
    if case == "file":
        ships = [(path, make_ship(path)) for path in EVERY_SHIP]
    elif case == "smack-flying":
        ships = [(case, ship_from_dict(smack_flying_doc(), "smack-flying.yaml"))]
    else:
        doc = polacre_with_mizen_topsail_doc()
        if case.endswith("deep"):
            sail = next(s for s in doc["sails"] if s["id"] == MIZEN_TOPSAIL)
            sail["centre_height_m"] = DEEP_MIZEN_TOPSAIL_CENTRE_M
        ships = [(case, ship_from_dict(doc, "polacre.yaml"))]
    for name, ship in ships:
        got = run_js(tmp_path, ship_state(ship), POLE_FIGURES)
        assert sorted(got["poles"]) == sorted(ship_poles(ship)), name
    if case == "file":
        # old: the smack's alone; with the tartane's two files, their topsails' yards on their
        # mains' heads (package 90, the tartane); with the polacre's two, her main topsail's and
        # main topgallant's yards on her pole main and her mizen topsail's on her mizen's head
        # (package 90, the polacre, measured on her files, 2026-12-10)
        assert [name for name, ship in ships if ship_poles(ship)] == [
            COASTGUARD_TARTANE,
            POLACRE_OF_WAR,
            POLACRE,
            SMACK,
            TARTANE,
        ]
    if case.startswith("polacre"):
        (ship,) = [s for _, s in ships]
        foot = ship.square_foot_m(MIZEN_TOPSAIL)
        lateen = ship.spars["mizzen.lateen_yard"].height_m
        assert (foot > lateen) == (not case.endswith("deep"))
        assert foot + 2 * ship.hull.spec.deck_height_m > lateen  # the old foot over it, both
        assert ship_poles(ship) == ([] if case.endswith("deep") else [MIZEN_TOPSAIL_YARD])


@needs_node
def test_a_pole_is_drawn_as_one_stick_with_no_doubling(tmp_path):
    """V2 (Design-Ship-Polacre.md §13: "her pole masts as single sticks"): the smack's main, a pole
    (no topmast to strike: the topsail yard crosses the mast's own head), is drawn from its foot on
    her deck to its head as its file has it, with no upper mast overlapping it by the doubling
    (DOUBLING), and her topsail yard hangs on it below its head."""
    data = ship_state(make_ship(SMACK))
    got = run_js(tmp_path, data, POLE_FIGURES)
    deck = data["graph"]["hull"]["deck_height_m"]
    mast = next(s for s in data["graph"]["spars"] if s["id"] == "main.mast")
    assert not [
        s
        for s in data["graph"]["spars"]
        if s.get("parent") == "main.mast"
        and s["class"] in ("topmast", "topgallant_mast", "royal_mast")
    ]
    pieces = [f["pts"] for f in got["masts"] if f["id"] == "main.mast"]
    top = max(p[1][2] for p in pieces)
    assert top == pytest.approx(deck + mast["height_m"])
    assert got["spars"]["main.mast"]["b"][2] == pytest.approx(top)
    assert got["spars"][POLE_TOPSAIL_YARD]["parent"] == "main.mast"
    assert got["spars"][POLE_TOPSAIL_YARD]["centre"][2] < top


@needs_node
@pytest.mark.parametrize(
    "state",
    [SailState.SET, SailState.SHEETED, SailState.LOOSED, SailState.IN_THE_GEAR, SailState.FURLED],
)
def test_a_poles_topsail_yard_is_drawn_down_on_the_yard_below_while_its_sail_is_not_set(
    tmp_path, state
):
    """V2 (A6, "amener en paquet", Lescallier 1791 p. 371): the smack's topsail yard stands at its
    file's height while its sail is set, and lies on the yard below, its square sail's, its slings
    YARD_ON_CAP over that yard's, while its sail is not set: sheeted home and not hoisted, loosed,
    in the gear or furled, her start among them. The yard below does not move; the topsail's clews
    stay at its arms. Before V2 the topsail yard stood at its file's height in every state (14.35
    m above her water against 11.15 m lowered: docs/dev/TuningNotes.md, "Package 90, the
    viewer")."""
    ship = make_ship(SMACK)
    data = _pole_state(ship, {POLE_TOPSAIL: state})
    got = run_js(tmp_path, data, POLE_FIGURES)
    deck = data["graph"]["hull"]["deck_height_m"]
    filed = {s["id"]: s for s in data["graph"]["spars"]}
    yard, below = got["spars"][POLE_TOPSAIL_YARD], got["spars"][YARD_BELOW]
    assert below["centre"][2] == pytest.approx(deck + filed[YARD_BELOW]["height_m"])
    if state is SailState.SET:
        assert yard["centre"][2] == pytest.approx(deck + filed[POLE_TOPSAIL_YARD]["height_m"])
        assert yard["hoist"] == 1
    else:
        assert yard["centre"][2] == pytest.approx(below["centre"][2] + YARD_ON_CAP)
        assert yard["hoist"] == 0
    corners = got["sails"][POLE_TOPSAIL]["corners"]
    lead = [corners[3], corners[2]]  # larboard and starboard clews
    arms = [below["a"], below["b"]]
    for clew, arm in zip(lead, arms, strict=True):
        mid = below["centre"]
        assert clew == pytest.approx([m + 0.9 * (a - m) for m, a in zip(mid, arm, strict=True)])


@needs_node
def test_the_smacks_topsail_drawn_lowered_as_the_game_serves_it(tmp_path):
    """V2 through the game's own routes (`take in the topsail`, A6's `take_in_pole`; `furl the
    topsail`, `furl_pole`): set, the yard at its file's height; while the halyards are let go and
    the sail clewed up (the served step, `lower_and_clew_up`) the yard halfway down; in its gear and
    furled, on the yard below; set again, aloft."""
    scenario = Scenario(wind_from_deg=0.0, wind_speed_kn=12.0, ship_heading_deg=292.5)
    world = make_world(7, SMACK, scenario)
    world.submit("all hands")
    topsail = world.ship.sails[POLE_TOPSAIL]

    def run_until(state: SailState, limit: int = 1500) -> None:
        for _ in range(limit):
            world.tick()
            if topsail.state is state and not world.ship.extra["evolutions"].instances:
                return
        raise AssertionError(f"the topsail never came to {state.value}")

    def drawn() -> dict:
        data = {"graph": queries.ship_graph(world.ship), "snap": queries.snapshot(world)}
        return run_js(tmp_path, data, POLE_FIGURES)["spars"]

    world.submit("set the topsail")
    run_until(SailState.SET)
    aloft = drawn()
    filed = world.ship.hull.spec.deck_height_m + world.ship.spars[POLE_TOPSAIL_YARD].height_m
    assert aloft[POLE_TOPSAIL_YARD]["centre"][2] == pytest.approx(filed)
    world.submit("take in the topsail")
    for _ in range(5):
        world.tick()
    (inst,) = world.ship.extra["evolutions"].instances
    assert inst.evo.id == "take_in_pole" and inst.step_name == "lower_and_clew_up"
    halfway = drawn()
    run_until(SailState.IN_THE_GEAR)
    lowered = drawn()
    on_below = lowered[YARD_BELOW]["centre"][2] + YARD_ON_CAP
    assert lowered[POLE_TOPSAIL_YARD]["centre"][2] == pytest.approx(on_below)
    assert halfway[POLE_TOPSAIL_YARD]["centre"][2] == pytest.approx(
        (on_below + aloft[POLE_TOPSAIL_YARD]["centre"][2]) / 2.0
    )
    world.submit("furl the topsail")
    run_until(SailState.FURLED)
    assert drawn()[POLE_TOPSAIL_YARD]["centre"][2] == pytest.approx(on_below)


@needs_node
@pytest.mark.parametrize("brace_deg", [0.0, 30.0, 60.0])
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_a_square_sail_over_a_yard_on_deck_with_its_flying_sail_hangs_from_its_own_yard(
    tmp_path, tack, brace_deg
):
    """V2, at the cause (Report-Package90-Tartane.md §14.2; the owner's note T-v of 2026-11-21: "the
    sheets on the loose foot should try to align with the topsail yard"): a yard on deck with its
    flying sail is no yard below. The smack's topsail over her square sail set flying and furled,
    that yard on deck with it, hangs from its own yard, loose-footed along it, as every square sail
    with no yard below does: head and foot SPREAD_OF_YARD of its yard, the foot square with the
    yard in plan however it is braced, as deep as its area over that breadth; its sheets come down
    to her drawn rail abreast its clews. Before V2 its clews went to the arms of the yard on deck,
    fore and aft, the foot 90 degrees askew of its yard square, and 26 degrees braced 64 (the
    tartane's, measured by her builder and here: docs/dev/TuningNotes.md)."""
    ship = ship_from_dict(smack_flying_doc(), "smack-flying.yaml")
    sign = 1.0 if tack == "starboard" else -1.0
    ship.spars[POLE_TOPSAIL_YARD].brace_angle = sign * math.radians(brace_deg)
    data = _pole_state(ship, {POLE_TOPSAIL: SailState.SET, "square_sail": SailState.FURLED}, tack)
    got = run_js(tmp_path, data, POLE_FIGURES)
    assert got["spars"][YARD_BELOW]["onDeck"]
    yard = got["spars"][POLE_TOPSAIL_YARD]
    length = 2.0 * yard["half"]
    head_l, head_r, clew_r, clew_l = got["sails"][POLE_TOPSAIL]["corners"]
    spread = SPREAD_OF_YARD * length
    assert math.dist(head_l, head_r) == pytest.approx(spread)
    assert math.dist(clew_l, clew_r) == pytest.approx(spread)
    foot = [b - a for a, b in zip(clew_l, clew_r, strict=True)]
    arm = yard["arm"]
    assert abs(foot[0] * arm[1] - foot[1] * arm[0]) == pytest.approx(0.0, abs=1e-9)  # in plan
    sail = next(s for s in data["graph"]["sails"] if s["id"] == POLE_TOPSAIL)
    assert head_l[2] - clew_l[2] == pytest.approx(sail["area_m2"] / spread)
    hull = data["graph"]["hull"]
    sheets = {ln["id"]: ln["pts"] for ln in got["lines"][POLE_TOPSAIL] if ln["cls"] == "sheet"}
    for side, clew in (("starboard", clew_r), ("larboard", clew_l)):
        start, end = sheets[f"topsail.sheet.{side}"]
        assert start == pytest.approx(clew)
        assert end == pytest.approx(rail_end(hull, clew[0], 1.0 if side == "starboard" else -1.0))


@needs_node
@pytest.mark.parametrize("area", [None, 20.0])
def test_with_its_flying_sail_set_the_yard_below_takes_the_clews_within_its_arms(tmp_path, area):
    """V2, and T-v5 (the owner's note of 2026-12-05 on the tartane's topsail over her tréou: "The
    head stays as cut, as it is with the topsail alone; not narrowed. The clews come to the tréou
    yard less widely than its arms: nearer her own foot's breadth"): the square sail set flying
    set, its yard aloft, the topsail over it, cut for her plain sail, has its head as cut with no
    yard below, SPREAD_OF_YARD of its own yard, never narrower; its clews come down onto the yard
    below, within its arms, spread from its own breadth toward CLEW_SPREAD of that yard by the
    share of the gap its own depth, its area over its head, falls short of; its sheets to the
    yard's arms, as every topsail's to the yard below. The fixture's topsail, 26 m2, is cut 3.75 m
    deep, deeper than the 3.5 m gap: its clews at its own breadth, 6.93 m apart; at 20 m2, cut
    2.89 m deep, they come 0.18 of the way out, 7.23 m apart. As at de2e0da its head was solved
    from the area against clews at nine-tenths of the yard below's arms, 8.64 m apart: 6.22 m."""
    doc = smack_flying_doc()
    if area is not None:
        next(s for s in doc["sails"] if s["id"] == POLE_TOPSAIL)["area_m2"] = area
    ship = ship_from_dict(doc, "smack-flying.yaml")
    data = _pole_state(ship, {POLE_TOPSAIL: SailState.SET, "square_sail": SailState.SET})
    got = run_js(tmp_path, data, POLE_FIGURES)
    below = got["spars"][YARD_BELOW]
    assert not below["onDeck"]
    head_l, head_r, clew_r, clew_l = got["sails"][POLE_TOPSAIL]["corners"]
    own = SPREAD_OF_YARD * 2.0 * got["spars"][POLE_TOPSAIL_YARD]["half"]
    assert math.dist(head_l, head_r) == pytest.approx(own)
    sail = next(s for s in data["graph"]["sails"] if s["id"] == POLE_TOPSAIL)
    filed = {s["id"]: s for s in data["graph"]["spars"]}
    gap = filed[POLE_TOPSAIL_YARD]["height_m"] - filed[YARD_BELOW]["height_m"]
    widest = CLEW_SPREAD * 2.0 * below["half"]
    shortfall = min(max(1.0 - sail["area_m2"] / own / gap, 0.0), 1.0)
    foot = own + (widest - own) * shortfall
    assert foot == pytest.approx(6.93 if area is None else 7.23, abs=0.005)
    assert own <= foot <= widest < 2.0 * below["half"]  # on the yard, within its arms
    mid, arm = below["centre"], below["arm"]
    for clew, sign in ((clew_l, -1.0), (clew_r, 1.0)):
        on_yard = [m + sign * a * foot / 2.0 for m, a in zip(mid, arm, strict=True)]
        assert clew == pytest.approx(on_yard)
    for ln in got["lines"][POLE_TOPSAIL]:
        if ln["cls"] == "sheet":
            assert ln["pts"][1] in (pytest.approx(below["a"]), pytest.approx(below["b"]))


SQUARES_AND_YARDS = """
    return d.states.map(s => {
      const sk = P.buildSkeleton(s.graph, s.snap);
      const sails = {};
      sk.figures.filter(f => f.kind === 'sail' && f.cls === 'square')
        .forEach(f => { sails[f.id] = f.corners; });
      const yards = {};
      Object.keys(sk.spars).forEach(id => {
        const r = sk.spars[id];
        if (r.arm && r.centre) yards[id] = {centre: r.centre, arm: r.arm, half: r.half,
                                            onDeck: !!r.onDeck};
      });
      return {sails: sails, yards: yards};
    });
"""


def _yards_below(graph: dict) -> dict[str, str]:
    """Each square yard's yard below, the yard next below it on its mast by the file's heights
    (client/projection.js: `yardBelowId`)."""
    filed = {s["id"]: s for s in graph["spars"]}

    def top(spec: dict) -> str:
        while spec.get("parent") in filed:
            spec = filed[spec["parent"]]
        return spec["id"]

    yards = [s for s in graph["spars"] if s["class"] == "yard"]
    below = {}
    for y in yards:
        lower = [
            o
            for o in yards
            if o is not y
            and top(o) == top(y)
            and (o.get("height_m") or 0) < (y.get("height_m") or 0)
        ]
        if lower:
            below[y["id"]] = max(lower, key=lambda o: o.get("height_m") or 0)["id"]
    return below


# The committed files with a square sail over a yard crossed only for flying sails: the tartane's
# two, her topsail over her tréou's yard (package 90, her builder; T-v5's case, drawn by
# `test_with_its_flying_sail_set_the_yard_below_takes_the_clews_within_its_arms`)
OVER_A_FLYING_YARD = {TARTANE: {"main.topsail"}, COASTGUARD_TARTANE: {"main.topsail"}}


@needs_node
@pytest.mark.parametrize("path", EVERY_SHIP)
def test_no_square_sail_between_two_standing_yards_moved_with_the_topsail_over_the_treou(
    tmp_path, path
):
    """T-v5 (the owner's note of 2026-12-05: "Check every committed ship for any other square
    sail whose head clamps or narrows this way between two standing yards"): every committed file
    with every sail she can bend bent and set, her yards braced to their limits and square on
    either tack, the wind on the beam: every square sail over a standing yard below has its clews
    at CLEW_SPREAD of that yard's arms, as before; none stands over a yard crossed only for flying
    sails but the tartanes' topsails over their tréou, on their builder's files, the case
    (`OVER_A_FLYING_YARD`; drawn by
    `test_with_its_flying_sail_set_the_yard_below_takes_the_clews_within_its_arms`). Her rows
    added when her files joined the tree; before, no committed file had one, and the assertion
    read that none did."""
    states = []
    for tack in ("starboard", "larboard"):
        sign = 1.0 if tack == "starboard" else -1.0
        for braced in (True, False):
            ship = make_ship(path)
            for sail in ship.sails.values():
                sail.state = SailState.SET
            for spar in ship.spars.values():
                if spar.is_yard:
                    spar.brace_angle = sign * spar.brace_limit if braced else 0.0
            states.append(ship_state(ship, awa=math.radians(90.0) * sign, tack=tack))
    graph = states[0]["graph"]
    filed = {s["id"]: s for s in graph["spars"]}
    below = _yards_below(graph)
    flying_yards = {
        y
        for y in filed
        if (on := [s for s in graph["sails"] if (s.get("roles") or {}).get("yard") == y])
        and all(s.get("flying") for s in on)
    }
    checked, over_flying = 0, set()
    for k, got in enumerate(run_js(tmp_path, {"states": states}, SQUARES_AND_YARDS)):
        for sail in graph["sails"]:
            y = (sail.get("roles") or {}).get("yard")
            if sail["class"] != "square" or y not in below or sail["id"] not in got["sails"]:
                continue
            b = below[y]
            gap = (filed[y].get("height_m") or 0) - (filed[b].get("height_m") or 0)
            if b not in got["yards"] or got["yards"][b]["onDeck"] or gap <= 0.5:
                continue
            if b in flying_yards:
                over_flying.add(sail["id"])
                continue
            yard = got["yards"][b]
            _hl, _hr, clew_r, clew_l = got["sails"][sail["id"]]
            for clew, sign in ((clew_l, -1.0), (clew_r, 1.0)):
                at = [
                    m + sign * a * CLEW_SPREAD * yard["half"]
                    for m, a in zip(yard["centre"], yard["arm"], strict=True)
                ]
                assert clew == pytest.approx(at, abs=1e-6), (k, sail["id"])
            checked += 1
    assert over_flying == OVER_A_FLYING_YARD.get(path, set()), path
    squares = [s for s in graph["sails"] if s["class"] == "square" and s["id"] not in over_flying]
    assert checked or not any((s.get("roles") or {}).get("yard") in below for s in squares)


@needs_node
@pytest.mark.parametrize("rig", ["smack-flying", "polacre-mizen-topsail"])
def test_a_pole_topsail_with_no_yard_standing_below_is_lowered_to_the_hounds(tmp_path, rig):
    """V2 (A6's words, "down to the hounds", where no square yard is crossed below): with no yard
    standing below it, a pole's topsail yard is lowered while its sail is not set to the hounds, the
    height the file gives the highest yard below it on its mast, of any class: the smack's square
    sail's yard's, its flying sail sent down on deck with it (the tartane's tréou's); the polacre's
    mizen lateen's slings."""
    if rig == "smack-flying":
        ship = ship_from_dict(smack_flying_doc(), "smack-flying.yaml")
        states = {POLE_TOPSAIL: SailState.FURLED, "square_sail": SailState.FURLED}
        yid, hounds_of = POLE_TOPSAIL_YARD, YARD_BELOW
    else:
        ship = ship_from_dict(polacre_with_mizen_topsail_doc(), "polacre.yaml")
        states = {MIZEN_TOPSAIL: SailState.IN_THE_GEAR}
        yid, hounds_of = MIZEN_TOPSAIL_YARD, "mizzen.lateen_yard"
    assert ship.on_pole(yid)
    data = _pole_state(ship, states)
    got = run_js(tmp_path, data, POLE_FIGURES)
    deck = data["graph"]["hull"]["deck_height_m"]
    filed = next(s for s in data["graph"]["spars"] if s["id"] == hounds_of)
    assert got["spars"][yid]["centre"][2] == pytest.approx(deck + filed["height_m"] + YARD_ON_CAP)
    assert got["spars"][yid]["hoist"] == 0


# ---------------------------------------------------------------------------
# Package 90 (the owner's note T-v2 of 2026-11-28 at the live look at V1 and V2: "a small rendering
# error in the lateens, on the forward end of them, which appears like a pinched section"): each
# edge of a sail bellied by its own length. A sail's belly was reckoned once for the whole sail
# (BELLY of the lesser of its depth and its head, a jib's of its foot and luff) and laid on every
# curved edge whatever that edge's length, so that a short edge bellied out into a thin tongue: a
# whole lateen's luff at its car, a settee's, a lug's; a jib's short leech. Mended where the belly
# is laid (`edgeControl`): no edge bellies more than BELLY of its own length, and an edge at least
# as long as the length the belly is reckoned by is drawn as it was
# ---------------------------------------------------------------------------

BELLY_SHARE = 0.12  # client/projection.js: BELLY


def _curved_edges(path: list) -> list[tuple[list, list, list]]:
    """The curved edges of a drawn path ([[P], [C, P], ...]): (from, control, to)."""
    out, prev = [], path[0][0]
    for seg in path[1:]:
        if len(seg) == 2:
            out.append((prev, seg[0], seg[1]))
        prev = seg[-1]
    return out


def _bulge(p: list, c: list, q: list, level: bool) -> float:
    """How far a quadratic edge stands off its chord at its middle: half its control's offset from
    the chord's middle; `level`, its offset across alone, the vertical part (a square sail's foot's
    sag, by design, FOOT_SAG of its depth) left out."""
    off = [ci - (pi + qi) / 2.0 for pi, ci, qi in zip(p, c, q, strict=True)]
    if level:
        off[2] = 0.0
    return math.hypot(*off) / 2.0


def test_an_edge_bellies_no_more_than_its_own_length_allows():
    """`edgeControl`: an edge at least as long as the length its sail's belly is reckoned by takes
    the whole belly, as every edge did before; a shorter one BELLY of its own length."""
    script = (
        f"const P = require({json.dumps(str(PROJECTION))});\n"
        "const belly = [2 * P.constants.BELLY * 10, 0, 0];\n"
        "process.stdout.write(JSON.stringify([\n"
        "  P.edgeControl([0, 0, 0], [0, 0, 20], belly, 10),\n"
        "  P.edgeControl([0, 0, 0], [0, 0, 10], belly, 10),\n"
        "  P.edgeControl([0, 0, 0], [0, 0, 0.3], belly, 10),\n"
        "]));\n"
    )
    if NODE is None:
        pytest.skip("Node is not installed")
    res = subprocess.run([NODE, "-e", script], capture_output=True, text=True, timeout=60)
    assert res.returncode == 0, res.stderr
    long_, even, short = json.loads(res.stdout)
    assert long_ == pytest.approx([2 * BELLY_SHARE * 10, 0.0, 10.0])
    assert even == pytest.approx([2 * BELLY_SHARE * 10, 0.0, 5.0])
    assert short == pytest.approx([2 * BELLY_SHARE * 0.3, 0.0, 0.15])


LUFF_FIGURES = """
    const sk = P.buildSkeleton(d.graph, d.snap);
    return sk.figures.filter(f => f.kind === 'sail' && f.id === d.sail).map(f => ({
      piece: f.piece || '', corners: f.corners, pts: P.flattenPath(f.path)}));
"""


def _luff_points(pieces: list) -> tuple[list, list, list]:
    """A four-cornered sail drawn from its cut, [throat, peak, clew, tack], cut at its mast: its
    tack, its throat and the points of its drawn luff between them, from the piece holding the tack
    (its outline runs throat, head, leech, foot, tack, luff, throat)."""
    throat, tack = pieces[0]["corners"][0], pieces[0]["corners"][3]
    for piece in pieces:
        pts = piece["pts"]
        at = [i for i, p in enumerate(pts) if math.dist(p, tack) < 1e-6]
        if at:
            return tack, throat, pts[at[-1] + 1 :]
    raise AssertionError("no piece holds the tack")


@needs_node
@pytest.mark.parametrize("sheet_deg", [8.0, 25.0, 60.0])
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_a_whole_lateens_short_luff_at_its_car_is_not_drawn_as_a_tongue(tmp_path, tack, sheet_deg):
    """The owner's note T-v2: a whole lateen's luff, the short lashing at its car (CUT_LUFF_M,
    0.30 m on the tartane's files), bellies no more than BELLY of its length off its chord, on
    either tack and at any sheet; its points lie between the tack and the throat. Before the mend
    it took the whole sail's belly, BELLY of the lesser of its leech and its head, and stood out a
    thin tongue: 2.56 m off the chord on her great lateen, 1.65 m on her mizen, measured; about a
    metre forward of the car as she was drawn on the quarter in the live look."""
    data = {**lateen_by_the_wind(tack, sheet_deg), "sail": LATEEN}
    pieces = run_js(tmp_path, data, LUFF_FIGURES)
    tack_at, throat, luff = _luff_points(pieces)
    assert luff and math.dist(luff[-1], throat) < 1e-6
    length = math.dist(tack_at, throat)
    assert length == pytest.approx(CUT_LUFF_M)
    for p in luff:
        assert _off_the_segment(p, tack_at, throat) <= BELLY_SHARE * length + 1e-6


@needs_node
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_the_bilanders_settee_luff_is_bellied_by_its_own_length(tmp_path, tack):
    """The same cause on a committed file (docs/dev/TuningNotes.md, "Package 90, the viewer"): the
    bilander's settee's luff, 1.81 m, bellied 1.35 m off its chord, three-quarters of its length,
    by the settee's whole belly; now no more than BELLY of its length."""
    ship = make_ship(BILANDER)
    ship.sails[SETTEE].state = SailState.SET
    set_sheet_angle(ship, ship.sails[SETTEE], math.radians(25.0))
    sign = 1.0 if tack == "starboard" else -1.0
    data = {**ship_state(ship, awa=math.radians(60.0) * sign, tack=tack), "sail": SETTEE}
    tack_at, throat, luff = _luff_points(run_js(tmp_path, data, LUFF_FIGURES))
    length = math.dist(tack_at, throat)
    assert length == pytest.approx(1.81, abs=0.01)
    for p in luff:
        assert _off_the_segment(p, tack_at, throat) <= BELLY_SHARE * length + 1e-6


EDGES_DRAWN = """
    return d.states.map(s => P.buildSkeleton(s.graph, s.snap).figures
      .filter(f => f.kind === 'sail' && f.path && f.state === 'set')
      .map(f => ({id: f.id, cls: f.cls, piece: f.piece || '', path: f.path})));
"""
FOOT_SAG_SHARE = 0.06  # client/projection.js: FOOT_SAG
WINDS_DEG = (40.0, 60.0, 90.0, 135.0)


def _every_sail_set(path: str) -> list[dict]:
    """`path` with every sail she can bend bent and set, the unbent among them, her yards braced
    to their limits and square, on either tack with the wind at each of WINDS_DEG: the states."""
    states = []
    for tack in ("starboard", "larboard"):
        sign = 1.0 if tack == "starboard" else -1.0
        for wind in WINDS_DEG:
            for braced in (True, False):
                ship = make_ship(path)
                for sail in ship.sails.values():
                    sail.state = SailState.SET
                for spar in ship.spars.values():
                    if spar.is_yard:
                        spar.brace_angle = sign * spar.brace_limit if braced else 0.0
                states.append(ship_state(ship, awa=math.radians(wind) * sign, tack=tack))
    return states


def _sag(p: list, c: list, q: list) -> float:
    """How far a quadratic edge stands up or down off its chord at its middle."""
    return abs(c[2] - (p[2] + q[2]) / 2.0) / 2.0


@needs_node
@pytest.mark.parametrize("path", EVERY_SHIP)
def test_no_set_sail_of_any_file_bellies_an_edge_past_its_own_length(tmp_path, path):
    """Every committed file with every sail she can bend bent and set (the unbent as filed among
    them: the ringtails, the storm staysails), her yards braced to their limits and square, on
    either tack with the wind at 40, 60, 90 and 135 degrees: every curved edge of every sail drawn,
    whole or in its pieces cut at its mast, stands off its chord across no more than BELLY of its
    own length (a jib's whole offset), and up or down no more than BELLY and FOOT_SAG of it (the
    belly lies along the sail's cloth, which a sprit topsail's tilts; the foot's sag is straight
    down). Before the mend the jibs' and staysails' short leeches passed it on eight files, by up
    to 0.22 of their length (the bilander's jib, 1.22 m off a 5.47 m leech), and the lugs', the
    settee's and the lateens' luffs; a ringtail's foot, of no length, sagged by the depth.
    The guard took a single wind and left the sails cut at their masts out (the reader, nudge 93):
    at 60 degrees a sprit topsail's cloth lies along the wind and draws no belly."""
    states = _every_sail_set(path)
    for k, figs in enumerate(run_js(tmp_path, {"states": states}, EDGES_DRAWN)):
        assert figs, k
        for fig in figs:
            jib = fig["cls"] == "jibheaded"
            for p, c, q in _curved_edges(fig["path"]):
                length = math.dist(p, q)
                where = (k, fig["id"], fig["piece"], round(length, 3))
                assert _bulge(p, c, q, not jib) <= BELLY_SHARE * length + 1e-6, where
                if not jib:
                    allowed = (BELLY_SHARE + FOOT_SAG_SHARE) * length + 1e-6
                    assert _sag(p, c, q) <= allowed, where


RINGTAILED = [
    f"data/ships/{name}.yaml"
    for name in ("corvette-20", "frigate-36", "privateer-schooner", "razee-44", "topsail-schooner")
]


@needs_node
@pytest.mark.parametrize("path", RINGTAILED)
def test_a_ringtail_set_hangs_no_spike_from_its_clew(tmp_path, path):
    """Nudge 93 (the reader): a ringtail's foot has no length, its clew and its tack at one point,
    and a drawing sail's foot sags no more than FOOT_SAG of its own length (`footSag`), so none is
    drawn: no point of the ringtail set lies under its lowest corner. Its foot sagged by the sail's
    depth, FOOT_SAG of it twice over, and once the belly was laid by each edge's own length it hung
    a spike straight down from its clew (0.80 m on the corvette's to 1.12 m on the schooners');
    before, a slanted loop. In the sail room on every file, bent and set here on either tack at
    every wind."""
    states = _every_sail_set(path)
    body = """
        return d.states.map(s => P.buildSkeleton(s.graph, s.snap).figures
          .filter(f => f.kind === 'sail' && f.id === 'ringtail')
          .map(f => ({state: f.state, corners: f.corners, pts: P.flattenPath(f.path)})));
    """
    for k, figs in enumerate(run_js(tmp_path, {"states": states}, body)):
        (fig,) = figs
        assert fig["state"] == "set", k
        lowest = min(c[2] for c in fig["corners"])
        assert min(p[2] for p in fig["pts"]) >= lowest - 1e-6, k


def test_a_path_cut_at_a_mast_keeps_its_curves():
    """`splitPathAtX` (nudge 93, the launch's lug): a closed path cut by the plane x = x0 into the
    part forward of it and the part abaft it, each quadratic edge split where it crosses the plane
    (de Casteljau) and kept a curve on its side, each part ending where it began, its cut a
    straight edge along the plane. A lens, its upper edge from (0, 0) to (2, 0) by the control
    (1, 1), its lower edge back by (1, -1), cut at x = 0.5: each edge crosses at a quarter of its
    run, 0.375 off the middle line."""
    script = (
        f"const P = require({json.dumps(str(PROJECTION))});\n"
        "const lens = [[[0, 0, 0]], [[1, 1, 0], [2, 0, 0]], [[1, -1, 0], [0, 0, 0]]];\n"
        "process.stdout.write(JSON.stringify(P.splitPathAtX(lens, 0.5)));\n"
    )
    if NODE is None:
        pytest.skip("Node is not installed")
    res = subprocess.run([NODE, "-e", script], capture_output=True, text=True, timeout=60)
    assert res.returncode == 0, res.stderr
    forward, abaft = json.loads(res.stdout)
    up, down = [0.5, 0.375, 0.0], [0.5, -0.375, 0.0]
    assert forward == [
        [pytest.approx(up)],
        [pytest.approx([1.25, 0.75, 0.0]), pytest.approx([2.0, 0.0, 0.0])],
        [pytest.approx([1.25, -0.75, 0.0]), pytest.approx(down)],
        [pytest.approx(up)],
    ]
    assert abaft == [
        [pytest.approx([0.0, 0.0, 0.0])],
        [pytest.approx([0.25, 0.25, 0.0]), pytest.approx(up)],
        [pytest.approx(down)],
        [pytest.approx([0.25, -0.25, 0.0]), pytest.approx([0.0, 0.0, 0.0])],
    ]


LUGGED_BOATS = [
    f"data/ships/boat-{name}.yaml"
    for name in ("cutter-23", "cutter-28", "launch-25", "launch-31", "yawl-16")
]


@needs_node
@pytest.mark.parametrize("path", LUGGED_BOATS)
def test_a_lug_cut_at_its_mast_draws_its_luff_as_one_curve(tmp_path, path):
    """Nudge 93 (the reader, the launch's lug: "its luff now lies along the mast with a slight kink
    where it meets it"): a sail cut at its mast is drawn in its pieces with its curves
    (`splitPathAtX`). The cut was made on its outline sampled at six points an edge, so each piece
    drew a curved edge as six straight ones, cornered between them; seen from the quarter a boat's
    lug's luff lies along its mast and its corners, 6 to 9 degrees on the launch's, showed against
    it. Each boat's lug stands forward of its mast from its tack to its throat: in the piece forward
    of the mast its luff is one curve, from the tack to the throat, on either tack at every wind."""
    body = """
        return d.states.map(s => P.buildSkeleton(s.graph, s.snap).figures
          .filter(f => f.kind === 'sail' && f.id === 'lug' && f.piece === 'forward')
          .map(f => ({corners: f.corners, path: f.path})));
    """
    for k, figs in enumerate(run_js(tmp_path, {"states": _every_sail_set(path)}, body)):
        (fig,) = figs
        throat, tack = fig["corners"][0], fig["corners"][3]
        luffs = [
            seg
            for before, seg in zip(fig["path"], fig["path"][1:], strict=False)
            if math.dist(before[-1], tack) < 1e-9 and math.dist(seg[-1], throat) < 1e-9
        ]
        assert len(luffs) == 1 and len(luffs[0]) == 2, k
        assert _bulge(tack, luffs[0][0], throat, True) > 0.1, k  # a curve, bellied


def test_a_foot_sags_no_more_than_its_own_length_allows():
    """`footSag`: a foot at least as long as the sail's depth sags FOOT_SAG of the depth, twice
    over (the quadratic peaks halfway to its control), straight down, as every foot did; a shorter
    one FOOT_SAG of its own length; one of no length, none."""
    script = (
        f"const P = require({json.dumps(str(PROJECTION))});\n"
        "process.stdout.write(JSON.stringify([\n"
        "  P.footSag([0, 0, 0], [20, 0, 0], 10),\n"
        "  P.footSag([0, 0, 0], [0, 3, 4], 10),\n"
        "  P.footSag([1, 2, 3], [1, 2, 3], 10),\n"
        "]));\n"
    )
    if NODE is None:
        pytest.skip("Node is not installed")
    res = subprocess.run([NODE, "-e", script], capture_output=True, text=True, timeout=60)
    assert res.returncode == 0, res.stderr
    long_, short, none = json.loads(res.stdout)
    assert long_ == pytest.approx([0.0, 0.0, -2 * FOOT_SAG_SHARE * 10])
    assert short == pytest.approx([0.0, 0.0, -2 * FOOT_SAG_SHARE * 5])
    assert none == pytest.approx([0.0, 0.0, 0.0])


@needs_node
@pytest.mark.parametrize("tack", ["larboard", "starboard"])
@pytest.mark.parametrize("braced", [False, True])
def test_a_course_whose_foot_is_longer_than_its_depth_sags_by_its_depth(tmp_path, tack, braced):
    """`footSag` on a ship file: a foot at least as long as the sail's depth sags FOOT_SAG of the
    depth, as every foot did before nudge 93, and not of its own length. The frigate's main course
    set, square and braced to her limit, on either tack: her clews straight under her head, her
    cloth upright and its belly level, so her foot's control stands straight under its chord's
    middle by the sag alone. Measured: her depth 10.197 m (her file's area over her head), her foot
    21.870 m, the sag 2 FOOT_SAG of the depth, 1.224 m."""
    ship = make_ship(FRIGATE)
    ship.sails["main.course"].state = SailState.SET
    yard = ship.spars["main.yard"]
    if braced:
        yard.brace_angle = (1 if tack == "larboard" else -1) * yard.brace_limit
    data = ship_state(ship, awa=(1 if tack == "starboard" else -1) * math.radians(60), tack=tack)
    body = """
      const f = P.buildSkeleton(d.graph, d.snap).figures
        .filter(f => f.kind === 'sail' && f.id === 'main.course');
      return f.map(f => ({corners: f.corners, path: f.path}));
    """
    (fig,) = run_js(tmp_path, data, body)
    a, _b, c, d = fig["corners"]
    depth, foot = math.dist(d, a), math.dist(c, d)
    control = fig["path"][3][0]
    middle = [(p + q) / 2 for p, q in zip(c, d, strict=True)]
    assert depth == pytest.approx(10.197, abs=1e-3) and foot == pytest.approx(21.870, abs=1e-3)
    assert c[2] == pytest.approx(d[2], abs=1e-9)  # the foot level, its chord's middle at its height
    assert math.hypot(a[0] - d[0], a[1] - d[1]) == pytest.approx(0.0, abs=1e-9)  # clew under head
    assert control[2] - middle[2] == pytest.approx(-2 * FOOT_SAG_SHARE * depth, abs=1e-9)
    assert control[2] - middle[2] == pytest.approx(-1.224, abs=1e-3)


# ---------------------------------------------------------------------------
# Package 90, V4 (docs/design/Plan-Package90.md §6; Design-Package90-Engine.md §6.2 and §13 item
# 3): a port's words by the log's "-deck" form. The viewer said "-deck" of the upper deck alone and
# every other deck by its bare word, where the log says the lower, the middle and the upper deck
# with "-deck" (`freesail/combat/ports.py`, `_DECKS_SAID_SO`: "The lee lower-deck ports are shut"):
# so the 74's and the 64's "a lower port", and a three-decker's "a middle port". Mended where the
# port's words are made (`portFigures`, by `DECKS_SAID_SO`): words alone
# ---------------------------------------------------------------------------

PORT_WORDS = """
  return d.states.map(s => P.buildSkeleton(s.graph, s.snap).figures
    .filter(f => f.part === 'port' || f.part === 'lid')
    .map(f => [f.deck, f.words]));
"""

# a port's words in each of its states, after its article and its deck's words
PORT_STATES = (", its lid shut", ", open", "'s lid, hauled up", ", shut, the sea at its sill")


def _guns_three_ways(ship) -> list[dict]:
    """Her graph and snapshot with every gun secured, run out, and run in shut by the sea."""
    states = []
    for state, shut in (("secured", False), ("run out", False), ("run in", True)):
        data = ship_state(ship)
        data["snap"]["guns"] = [
            {"id": g["id"], "state": state, "loaded": False, "shut": shut, "fired": 0}
            for g in data["graph"]["guns"]
        ]
        states.append(data)
    return states


def _port_words(tmp_path: Path, ship) -> dict[str, set[str]]:
    """Every port's and lid's words, by deck, her guns secured, run out and shut by the sea."""
    out: dict[str, set[str]] = {}
    for figs in run_js(tmp_path, {"states": _guns_three_ways(ship)}, PORT_WORDS):
        for deck, words in figs:
            out.setdefault(deck, set()).add(words)
    return out


@needs_node
def test_the_viewer_says_with_deck_the_decks_the_log_says_so():
    """The one list of the decks said "-deck", the log's (`combat/ports.py`), held by the viewer
    as the same list (`DECKS_SAID_SO`)."""
    res = subprocess.run(
        [
            NODE,
            "-e",
            f"process.stdout.write(JSON.stringify(require({json.dumps(str(PROJECTION))})"
            ".constants.DECKS_SAID_SO))",
        ],
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert res.returncode == 0, res.stderr
    assert json.loads(res.stdout) == list(lee_ports._DECKS_SAID_SO) == ["lower", "middle", "upper"]


@needs_node
@pytest.mark.parametrize("path", PROFILED)
def test_every_port_is_named_by_its_deck_as_the_log_names_it(tmp_path, path):
    """On every file, each port and lid says its deck as the log does, "-deck" after the lower,
    the middle and the upper deck and every other deck its own word, with its article, in each of
    its states, or "an empty" port; words alone (measured: no figure moves)."""
    for deck, said in _port_words(tmp_path, make_ship(path)).items():
        deck_words = f"{deck}-deck" if deck in lee_ports._DECKS_SAID_SO else deck
        a_port = ("an " if deck_words[0] in "aeiou" else "a ") + deck_words + " port"
        allowed = {a_port + s for s in PORT_STATES} | {f"an empty {deck_words} port, its lid shut"}
        assert said <= allowed, (deck, said - allowed)


@needs_node
@pytest.mark.parametrize("path", [SEVENTY_FOUR, SIXTY_FOUR])
def test_the_74s_and_the_64s_lower_ports_are_lower_deck_ports(tmp_path, path):
    """V4's move, old beside new: the 74's and the 64's lower ports were "a lower port, its lid
    shut", "a lower port, open", "a lower port's lid, hauled up" and "a lower port, shut, the sea
    at its sill"; now "a lower-deck port" in each, as the log's "the lee lower-deck ports". Their
    upper and quarterdeck ports say what they said."""
    said = _port_words(tmp_path, make_ship(path))
    assert said["lower"] == {"a lower-deck port" + s for s in PORT_STATES}
    assert said["upper"] == {"an upper-deck port" + s for s in PORT_STATES}
    assert said["quarterdeck"] >= {"a quarterdeck port" + s for s in PORT_STATES}


@needs_node
def test_a_three_deckers_middle_ports_are_middle_deck_ports(tmp_path):
    """On the three-decker probe (`three_decker_probe`, the 74 with a third gun deck): her middle
    ports were "a middle port"; now "a middle-deck port", as the log's "the lee middle-deck ports",
    between her "lower-deck" and her "upper-deck" ports."""
    said = _port_words(tmp_path, three_decker_probe())
    for deck in ("lower", "middle"):
        assert said[deck] == {f"a {deck}-deck port" + s for s in PORT_STATES}
    assert said["upper"] == {"an upper-deck port" + s for s in PORT_STATES}


# ---------------------------------------------------------------------------
# Package 90 (nudge 97; the Concepción's report at 3d073ee5, §B.7 item 1): two of the viewer's
# drawing rules met by the Purísima Concepción's file, her data found sound by her builder. A lower
# mast's foot was sorted behind the deck strip it stands on, and a band's end stood off the side
# beside a closure. Her file is on her builder's branch, so each rule is proved here on a committed
# file changed in memory as hers stands.
# ---------------------------------------------------------------------------

# the frigate's stations and upper deck's points dropped between these, from her main mast's foot
LONG_STRIP_FROM_M, LONG_STRIP_TO_M = -1.98, 3.0
FOOT_CLEAR_M = 0.01  # the client's: a foot sorts this much nearer than each strip it stands on


def _frigate_with_a_long_strip_under_her_main_mast() -> dict:
    """The frigate's graph with her stations and her upper deck's points dropped from her main
    mast's foot (x -1.99) to 3 m forward of it: the strip of her upper deck under the mast runs
    from x -2.07 to 3.25, 5.32 m, its middle 2.6 m forward of the mast (the Concepción's, 1.76 m
    between her ports' stations, her main mast 0.08 m forward of one)."""
    graph = copy.deepcopy(graph_of(FRIGATE))
    hull = graph["hull"]
    kept = [s for s in hull["stations"] if not LONG_STRIP_FROM_M < s[0][0] < LONG_STRIP_TO_M]
    hull["stations"] = kept
    upper = hull["profile"]["decks_m"]["upper"]
    upper[:] = [p for p in upper if not LONG_STRIP_FROM_M < p[0] < LONG_STRIP_TO_M]
    return graph


FOOT_X = """
    const sk = P.buildSkeleton(d.graph, null);
    return sk.figures.find(f => f.kind === 'spar' && f.piece === 'foot' && f.id === d.id).pts[0][0];
"""


@needs_node
@pytest.mark.parametrize("meet", [False, True])
def test_a_lower_masts_foot_is_sorted_before_its_deck_however_far_along_its_strip_it_stands(
    tmp_path, meet
):
    """A lower mast's foot sorts FOOT_CLEAR_M nearer than each deck strip it stands on, or nearer
    (`onDecks`, `sortDepth`), in every view of `test_a_lower_masts_foot_is_sorted_behind_the_near_
    side`, and still behind the near side. Old beside new, on the frigate with a long strip under
    her main mast: seen on the bow the strip sorted 1.233 m nearer than her foot, and was drawn over
    it; now 0.010 m farther. The other six views as they were, 0.328 to 2.355 m. (The Concepción's
    main mast on the quarter: 0.066 m nearer, now 0.010 m farther.) With `meet`, a point of her
    upper deck at her foot's x on its own line, so that she stands where two strips meet, the short
    one abaft and the long one forward, before both (the bilander's fore mast stands so)."""
    graph = _frigate_with_a_long_strip_under_her_main_mast()
    if meet:
        x = run_js(tmp_path, {"graph": graph, "id": "main.mast"}, FOOT_X)
        upper = graph["hull"]["profile"]["decks_m"]["upper"]
        upper.append([x, interp([(p[0], p[1]) for p in upper], x)])
        upper.sort(key=lambda p: p[0])
    got = run_js(tmp_path, {"graph": graph}, FOOT_SORTED)
    main = [g for g in got if g["id"] == "main.mast"]
    assert len(main) == 7
    for g in main:
        assert g["decks"] and min(g["decks"]) > g["foot"] + 1e-3, g["view"]
        assert max(g["near"]) < g["foot"] - 1e-3, g["view"]
    (bow,) = [g for g in main if g["view"] == "on the bow"]
    assert min(bow["decks"]) - bow["foot"] == pytest.approx(FOOT_CLEAR_M, abs=1e-6)


def _seventy_four_with_a_port_in_her_closure() -> dict:
    """The 74's hull with a lower-deck port added aft of her aftmost, at x -23.50, its sill at
    1.95 m (her tier's sill line 1.97 m at her aftmost): its band's after end, half a port aft of
    it at x -24.02, stands aft of her aftmost station (x -23.77) in the closure to her stern,
    across her knuckle's height, 2.10 m, where her stern's line runs level from her post out to her
    counter's edge (the Concepción's lower tier's after end at x -28.775, across her knuckle at
    2.82 m)."""
    hull = copy.deepcopy(graph_of(SEVENTY_FOUR)["hull"])
    lower = hull["profile"]["ports_m"]["lower"]
    lower.insert(0, [-23.50, 1.95, lower[0][2]])
    return hull


@needs_node
def test_a_bands_end_steps_with_the_side_where_the_side_steps(tmp_path):
    """Beside a closure the side runs at each height to the stern's line, and where that line runs
    level (a counter's knuckle) the side steps: just under it toward the post, just over it toward
    the counter's edge. A band's end there takes a corner wherever the side at its x bends off the
    straight between two others, and steps with it (`onTheSide`). Old beside new, on the 74 with a
    port in her closure: her band's after end stood 0.465 m off her side between its corners; now
    within 2 mm of it, its step at her knuckle the side's own, 4.196 m under and 4.727 m over."""
    got = run_js(tmp_path, {"hull": _seventy_four_with_a_port_in_her_closure()}, BANDS)
    for f in got:
        sign = 1.0 if f["side"] == "starboard" else -1.0
        for p, hb in zip(f["pts"], f["hb"], strict=True):
            assert sign * p[1] == pytest.approx(hb, abs=1e-9)
        assert f["off"] <= 0.002, (f["part"], f["pts"][0])
        _the_steps_are_the_sides(f["steps"])
    steps = [st for f in got for st in f["steps"]]
    assert len(steps) == 2  # her band's after end, a side each
    for st in steps:
        assert st["x"] == pytest.approx(-24.02, abs=1e-9)
        assert st["z"] == pytest.approx(2.10, abs=1e-6)
        assert (st["lo"], st["hi"]) == pytest.approx((4.1955, 4.7272), abs=1e-4)


# The third rule (the Concepción's report at b451dea4, §C.2): a brace leads to the nearest lower
# mast more than half a metre abaft its yard (`mastAftOf`), and a yard is slung before its mast
# (YARD_BEFORE_MAST_OF_BEAM, of her beam): on a mast upright, or nearly, in a broad ship, the yard
# hangs more than half a metre forward of its own mast's foot, which the rule found
BRACE_ENDS = """
    const sk = P.buildSkeleton(d.graph, d.snap || null);
    return {braces: sk.figures.filter(f => f.kind === 'line' && f.cls === 'brace')
      .map(f => ({id: f.id, of: f.of, to: f.pts[1]}))};
"""
MAST_BY_X_M = 0.05


def _own_lower_mast(graph: dict, spar_id: str) -> str | None:
    """The lower mast a spar stands on, by its parents; None for one on no mast."""
    spars = {s["id"]: s for s in graph["spars"]}
    sid = spar_id
    while spars[sid].get("parent"):
        sid = spars[sid]["parent"]
    return sid if spars[sid]["class"] == "mast" else None


@needs_node
@pytest.mark.parametrize("path", PROFILED)
def test_a_brace_leads_aft_to_the_next_mast_and_never_to_its_own(tmp_path, path):
    """A brace that ends at a mast ends at the next lower mast abaft its yard's own, never at its
    own (`mastAftOf`); one with none abaft comes to her rail (`test_each_line_that_comes_down_ends_
    on_her_drawn_rail`). Old beside new: the 74's, the 64's and the razee's fore yards' braces (the
    fore yard's, the topsail's and the topgallant's, a side each) ended on their own fore mast, at x
    19.84, 19.23 and 19.22 m, their yards slung 0.71, 0.50 to 0.59 and 0.51 to 0.60 m forward of its
    foot; now on the main mast, at x -2.81, -2.78 and -2.84, as every other file's fore yards' do.
    Every other brace of every file as it was, the 74's raked mizzen's on her rail among them. As
    filed, with no snapshot: a royal furled is on deck with its yard, its braces not drawn; with
    every sail set, the case below."""
    graph = graph_of(path)
    got = run_js(tmp_path, {"graph": graph}, BRACE_ENDS)
    _each_brace_leads_aft_of_its_own_mast(got["braces"], graph)


@needs_node
@pytest.mark.parametrize("path", PROFILED)
def test_a_brace_leads_aft_to_the_next_mast_with_every_sail_set_royals_and_all(tmp_path, path):
    """The case above with every sail she has set, braced sharp up (`fully_dressed`, each sail by
    id): her royals aloft, every brace of a yard on a mast drawn, none left out of the reading. Old
    beside new (nudge 103, the lead's reader): the 74's fore royal yard's two braces, aloft with
    her royal set or in its gear, ended on her own fore mast, at x 19.84, 24.36 m up; now on her
    main mast, at x -2.81, 27.56 m, as her other fore yards' do. The royals' braces of the seven
    other files that cross them end as they did."""
    data = fully_dressed(path, "larboard", extra=tuple(make_ship(path).sails))
    graph = data["graph"]
    got = run_js(tmp_path, data, BRACE_ENDS)
    on_a_mast = {
        ln["id"]
        for ln in graph["lines"]
        if ln["class"] == "brace" and _own_lower_mast(graph, ln["of"]) is not None
    }
    assert on_a_mast <= {b["id"] for b in got["braces"]}
    _each_brace_leads_aft_of_its_own_mast(got["braces"], graph)


def _each_brace_leads_aft_of_its_own_mast(braces: list, graph: dict) -> None:
    """Each brace that ends at a mast ends at the next lower mast abaft its yard's own."""
    x_of = {s["id"]: s["x_m"] for s in graph["spars"] if s["class"] == "mast"}
    masts = sorted(x_of, key=lambda m: -x_of[m])  # forward to aft
    for brace in braces:
        own = _own_lower_mast(graph, brace["of"])
        if own is None:
            continue
        # a mast by its x (its foot's, or its file's where its rake carries its foot aft), the
        # masts metres apart; a brace led to one stands 0.3 m off the middle line
        at = [m for m in masts if abs(x_of[m] - brace["to"][0]) < MAST_BY_X_M]
        assert own not in at, brace["id"]
        if at and abs(abs(brace["to"][1]) - 0.3) < 1e-9:
            assert masts.index(at[0]) == masts.index(own) + 1, brace["id"]


@needs_node
@pytest.mark.parametrize("rake", ["as filed", "upright"])
@pytest.mark.parametrize("tack", ["starboard", "larboard"])
def test_an_upright_mizzens_yards_brace_to_the_rail_as_a_raked_ones_do(tmp_path, rake, tack):
    """The 74's mizzen as filed, raked 2.91 degrees aft, and stood upright (in memory, as the
    Concepción's masts stand as measured): her mizzen yards' braces come to her rail either way,
    her lines on the rail her file's set (`LINES_ON_THE_RAIL`). Old beside new, upright: her
    mizzen yards hung 0.71 m forward of her mizzen's foot, and their six braces ended up her own
    mizzen, at x -17.43, 21.1 to 23.9 m up; now on her rail, at x -20.56 to -24.20, as raked."""
    data = fully_dressed(SEVENTY_FOUR, tack)
    if rake == "upright":
        (mizzen,) = [s for s in data["graph"]["spars"] if s["id"] == "mizzen.mast"]
        assert mizzen["rake"] == pytest.approx(math.radians(2.91), abs=1e-3)
        mizzen["rake"] = 0.0
    got = run_js(tmp_path, data, LINE_ENDS)
    on_the_rail = assert_every_end_is_on_the_rail_or_up_in_the_rig(got, data["graph"], tack)
    assert on_the_rail == LINES_ON_THE_RAIL[SEVENTY_FOUR]


# ---------------------------------------------------------------------------
# Package 90, V3 (the tartane's design §10 item 6; A4; the lead's nudge 106): the boat in tow
# ---------------------------------------------------------------------------

TOWED_ASTERN_M = 12.0  # the engine's (`world/boats.py`): her painter's scope, taffrail to stem
# Her lines, the yawl's (`BOAT_LINES`), each of her length: her widest half-breadth at the
# gunwale, the gunwale's height at her stem head and her transom's half-breadth at it
BOAT_HALF_BEAM_OF_LENGTH = 0.122
BOAT_STEM_HEAD_OF_LENGTH = 0.069
BOAT_TRANSOM_OF_LENGTH = 0.045
BOAT_TRANSOM_HEIGHT_OF_LENGTH = 0.051  # her gunwale at her transom, where a second boat's painter
# her outside, as drawn from any side; her inside (seen from above alone, package 135) has its own
# test, `test_a_towed_boats_inside_is_seen_from_above_alone_and_moves_no_level_view`
BOAT_FIGURES = """
    const sk = P.buildSkeleton(d.graph, d.snap);
    const pick = r => ({
      boat: r.figures.filter(f => f.kind === 'boat' && f.part !== 'inside')
        .map(f => ({part: f.part, side: f.side || null, pts: f.pts, outward: f.outward || null})),
      painter: r.figures.filter(f => f.kind === 'line' && f.cls === 'painter').map(f => f.pts),
    });
    const views = (d.views || []).map(([deg, heel]) => {
      const r = P.project(sk, deg * Math.PI / 180, heel);
      return Object.assign(pick(r), {kinds: r.figures.map(f => f.kind)});
    });
    return Object.assign(pick(sk), {frame: sk.frame, views});
"""


@pytest.fixture(scope="module")
def towing(tmp_path_factory):
    """The tartane probe with her boat towed astern (`tests/test_boat_towed.py`'s: her 15-ft boat
    on the 16-ft yawl's file), in a world: the graph and the snapshot the game serves, her boat in
    tow; and the snapshot with her boat away from her painter, sent on an errand."""
    doc = tartane_probe_doc()
    doc["boats"][0]["towed"] = True
    path = write_ship(doc, tmp_path_factory.mktemp("towing"), "tartane-towed")
    scenario = Scenario(
        wind_from_deg=0.0, wind_speed_kn=12.0, ship_heading_deg=90.0, ship_speed_kn=3.0
    )
    world = make_world(7, str(path), scenario)
    graph, in_tow = queries.ship_graph(world.ship), queries.snapshot(world)
    world.dealings.boat = BoatState(away=True, boat_id="boat")
    away = queries.snapshot(world)
    return SimpleNamespace(graph=graph, in_tow=in_tow, away=away)


def _taffrail(graph: dict) -> list[float]:
    """The taffrail on the middle line, as the drawing has it: the stern's line's top."""
    x, z = graph["hull"]["profile"]["stern_m"][-1]
    return [x, 0.0, z]


@needs_node
def test_a_boat_towed_astern_is_drawn_on_her_painter_at_her_length_on_the_water(tmp_path, towing):
    """V3: the boat her file tows astern, served by the graph (her id, name, `towed` and length)
    and in tow by the snapshot, is drawn on the middle line astern on her painter: TOWED_ASTERN_M
    from the taffrail to her stem head, her length abaft it, on the water up to her gunwale, on the
    yawl's lines scaled to her length (her sides in five strips a side, each seen from its own
    side, her gunwale on either side and her transom). Old: no boat drawn.

    Moved, old beside new (the boat's build, the engine's `20afc0a5`: her place served beside
    `in_tow`, Design-Package90-Boat.md §2.5, item 1): old, the snapshot served her
    `{"id", "in_tow": true}`; new, with `place` "in_tow". The drawing read `in_tow` then, and
    reads her `place` since the boat's viewer list (§2.5, item 2)."""
    boats = towing.graph["boats"]
    assert boats == [{"id": "boat", "name": "the boat", "towed": True, "length_m": 4.572}]
    in_tow = [{"id": "boat", "in_tow": True, "place": "in_tow"}]
    assert towing.in_tow["boats"] == in_tow  # old: no "place"
    got = run_js(tmp_path, {"graph": towing.graph, "snap": towing.in_tow}, BOAT_FIGURES)
    length = boats[0]["length_m"]
    aft = _taffrail(towing.graph)
    stem = aft[0] - TOWED_ASTERN_M
    (painter,) = got["painter"]
    assert painter[0] == pytest.approx(aft, abs=1e-9)
    assert painter[1] == pytest.approx([stem, 0.0, BOAT_STEM_HEAD_OF_LENGTH * length], abs=1e-9)
    parts = [(f["part"], f["side"]) for f in got["boat"]]
    for side in ("starboard", "larboard"):
        assert parts.count(("side", side)) == 5 and parts.count(("gunwale", side)) == 1
    assert parts.count(("transom", None)) == 1 and len(parts) == 13
    pts = [p for f in got["boat"] for p in f["pts"]]
    assert min(p[0] for p in pts) == pytest.approx(stem - length, abs=1e-9)
    assert max(p[0] for p in pts) == pytest.approx(stem, abs=1e-9)
    assert min(p[2] for p in pts) == 0.0  # on the water
    assert max(abs(p[1]) for p in pts) == pytest.approx(BOAT_HALF_BEAM_OF_LENGTH * length)
    (transom,) = [f for f in got["boat"] if f["part"] == "transom"]
    assert [p[0] for p in transom["pts"]] == pytest.approx([stem - length] * 4, abs=1e-9)
    assert max(p[1] for p in transom["pts"]) == pytest.approx(BOAT_TRANSOM_OF_LENGTH * length)
    for f in got["boat"]:
        if f["part"] == "side":
            assert f["outward"][1] * (1 if f["side"] == "starboard" else -1) > 0


@needs_node
def test_a_boat_in_tow_floats_upright_as_she_heels_and_is_painted_where_she_lies(tmp_path, towing):
    """Her figures are drawn unheeled (`upright`), as she floats on the water astern, and her
    painter's inboard end heels with the ship; seen from abaft she is painted over the ship's hull,
    nearer, and from ahead under it, the ship between."""
    views = [[90.0, 0.0], [90.0, 0.35], [180.0, 0.0], [0.0, 0.0]]
    data = {"graph": towing.graph, "snap": towing.in_tow, "views": views}
    upright, heeled, astern, ahead = run_js(tmp_path, data, BOAT_FIGURES)["views"]
    assert upright["boat"] and heeled["boat"] == upright["boat"]
    (level,), (heel,) = upright["painter"], heeled["painter"]
    assert heel[1] == level[1] and heel[0] != pytest.approx(level[0])
    kinds = astern["kinds"]
    assert kinds.index("boat") > max(i for i, k in enumerate(kinds) if k == "hull")
    kinds = ahead["kinds"]
    if "boat" in kinds:
        assert max(i for i, k in enumerate(kinds) if k == "boat") < kinds.index("hull")


@needs_node
def test_a_boat_away_from_her_painter_is_not_drawn_and_the_frame_lets_her_go(tmp_path, towing):
    """Served away (sent on an errand: `keep_in_tow`'s rule), she and her painter are not drawn,
    and the frame lets her go: it is the ship's alone, as with no boat served, so the view
    rescales in one step as she is sent and again as she comes back (the owner's T-h and B-7;
    Design-Package90-Boat.md §2.5, item 3). In tow, the frame is the ship's and her box. With no
    snapshot, a static drawing, she is drawn as the graph serves her.

    Moved, old beside new (the boat's viewer list): old, the frame held her place astern all the
    same, `away["frame"] == in_tow["frame"]` (T-f's fixed frame, taken for the boat by V3); new,
    the frame away is the ship's alone. Her place served beside `in_tow` (the engine's
    `20afc0a5`): old, the snapshot served her `{"id", "in_tow": false}`; new, with `place`
    "away"."""
    away = [{"id": "boat", "in_tow": False, "place": "away"}]
    assert towing.away["boats"] == away  # old: no "place"
    ship_alone = {k: x for k, x in towing.graph.items() if k != "boats"}
    alone = run_js(tmp_path, {"graph": ship_alone, "snap": towing.away}, BOAT_FIGURES)
    away = run_js(tmp_path, {"graph": towing.graph, "snap": towing.away}, BOAT_FIGURES)
    in_tow = run_js(tmp_path, {"graph": towing.graph, "snap": towing.in_tow}, BOAT_FIGURES)
    static = run_js(tmp_path, {"graph": towing.graph, "snap": None}, BOAT_FIGURES)
    assert away["boat"] == [] and away["painter"] == []
    assert away["frame"] == alone["frame"]  # old: away["frame"] == in_tow["frame"]
    n = len(alone["frame"])
    assert in_tow["frame"][:n] == alone["frame"] and len(in_tow["frame"]) == n + 8
    xs = [p[0] for p in in_tow["frame"][n:]]
    length = towing.graph["boats"][0]["length_m"]
    stem = _taffrail(towing.graph)[0] - TOWED_ASTERN_M
    assert min(xs) == pytest.approx(stem - length) and max(xs) == pytest.approx(stem)
    assert static["boat"] == in_tow["boat"] and static["painter"] == in_tow["painter"]


@needs_node
def test_a_second_boat_in_tow_hangs_from_the_boat_before_her_in_tow(tmp_path, towing):
    """Two boats served (a file that tows a second beside her errands' boat; the probe's boat
    served twice, the second as "the yawl"): the second hangs on her painter from the first's
    transom while the first is in tow, and from the taffrail while the first is away, the frame
    holding the boats drawn alone (the boat's viewer list, Design-Package90-Boat.md §2.5, item
    3). Old: the first's place astern was held in tow or not, and the second hung from it."""
    first = towing.graph["boats"][0]
    graph = dict(towing.graph, boats=[first, dict(first, id="yawl", name="the yawl")])

    def served(place):
        boats = [
            {"id": "boat", "in_tow": place == "in_tow", "place": place},
            {"id": "yawl", "in_tow": True, "place": "in_tow"},
        ]
        return dict(towing.in_tow, boats=boats)

    both = run_js(tmp_path, {"graph": graph, "snap": served("in_tow")}, BOAT_FIGURES)
    one = run_js(tmp_path, {"graph": graph, "snap": served("away")}, BOAT_FIGURES)
    length, aft = first["length_m"], _taffrail(towing.graph)
    stem = aft[0] - TOWED_ASTERN_M
    stern = [stem - length, 0.0, BOAT_TRANSOM_HEIGHT_OF_LENGTH * length]
    first_painter, second_painter = both["painter"]
    assert first_painter[0] == pytest.approx(aft, abs=1e-9)
    assert second_painter[0] == pytest.approx(stern, abs=1e-9)
    assert second_painter[1][0] == pytest.approx(stern[0] - TOWED_ASTERN_M, abs=1e-9)
    (painter,) = one["painter"]  # old: from the first's transom, she away
    assert painter[0] == pytest.approx(aft, abs=1e-9)
    assert painter[1][0] == pytest.approx(stem, abs=1e-9)
    assert len(one["boat"]) == 13 and len(both["boat"]) == 26
    assert len(one["frame"]) == len(both["frame"]) - 8


BOAT_INSIDE = """
    const sk = P.buildSkeleton(d.graph, d.snap);
    const bare = Object.assign({}, sk, {figures: sk.figures.filter(f => f.part !== 'inside')});
    const inside = sk.figures.filter(f => f.part === 'inside');
    let seen = 0, moved = 0, views = 0;
    for (let deg = 0; deg < 360; deg += 15) {
      for (const heel of [-0.3, 0, 0.3]) {
        const a = P.project(sk, deg * Math.PI / 180, heel);
        const b = P.project(bare, deg * Math.PI / 180, heel);
        seen += a.figures.filter(f => f.part === 'inside').length;
        if (JSON.stringify(a) !== JSON.stringify(b)) moved++;
        views++;
      }
    }
    const rim = sk.figures.filter(f => f.kind === 'boat' && f.part === 'gunwale').map(f => f.pts);
    return {seen, moved, views, rim, inside: inside.map(
      f => ({kind: f.kind, cls: f.cls, pts: f.pts, outward: f.outward, upright: f.upright}))};
"""


@needs_node
def test_a_towed_boats_inside_is_seen_from_above_alone_and_moves_no_level_view(tmp_path, towing):
    """Her inside (package 135, nudge 428): her sides' and transom's inner faces and her bottom
    boards, twelve figures with their way up, so that a view that looks level, every plain drawing
    of her, draws none of them and is what it is without them, from every side and at any heel; the
    orbit, whose eye looks down, draws them (`tests/test_ship_gl_boat.py`). They lie within her: no
    broader than her gunwales, no higher, and above the water."""
    got = run_js(tmp_path, {"graph": towing.graph, "snap": towing.in_tow}, BOAT_INSIDE)
    assert (got["seen"], got["moved"], got["views"]) == (0, 0, 72)
    assert len(got["inside"]) == 12
    assert [f["cls"] for f in got["inside"]].count("strip boards") == 1
    starboard, larboard = got["rim"]
    xs = [p[0] for p in starboard]
    for f in got["inside"]:
        assert f["kind"] == "boat" and f["outward"] == [0, 0, 1] and f["upright"] is True
        for x, y, z in f["pts"]:
            assert xs[0] < x < xs[-1]
            assert abs(y) < max(interp([(p[0], p[1]) for p in starboard], x), 1e-9)
            assert 0 < z <= max(p[2] for p in starboard)
    assert [p[1] for p in larboard] == pytest.approx([-p[1] for p in starboard])


# Her graph served once, as the client fetches it on following her (`client/app.js`), and her
# snapshots as her boat's place changes; each projected on her starboard beam, upright
BOAT_PLACES = """
    return d.snaps.map(snap => {
      const sk = P.buildSkeleton(d.graph, snap);
      const r = P.project(sk, Math.PI / 2, 0);
      return {
        boat: sk.figures.filter(f => f.kind === 'boat' && f.part !== 'inside').length,
        inside: sk.figures.filter(f => f.kind === 'boat' && f.part === 'inside').length,
        painter: sk.figures.filter(f => f.kind === 'line' && f.cls === 'painter').map(f => f.pts),
        frame: sk.frame, bounds: r.bounds,
      };
    });
"""
BOAT_SCENARIO = Scenario(
    wind_from_deg=0.0, wind_speed_kn=12.0, ship_heading_deg=90.0, ship_speed_kn=3.0
)


@needs_node
@pytest.mark.parametrize("path", EVERY_SHIP)
def test_every_ships_boat_is_drawn_while_in_tow_and_the_view_rescales_in_one_step(tmp_path, path):
    """The boat's viewer list (Design-Package90-Boat.md §2.5; the owner's T-h, B-1 and B-7). Her
    graph is served once, as the client fetches it on following her, her boat aboard (`towed`
    false). Then her snapshots, as the engine serves her boat's place: aboard; veered astern
    (`put_in_tow`, as `veer the boat astern` ends); away on an errand from the tow; hoisted in
    again (`take_aboard`); lost.
    - In tow she is drawn on her painter, TOWED_ASTERN_M from the taffrail to her stem head and
      her length abaft it (items 1 and 2), and the frame is the ship's and her box.
    - Aboard, away or lost she is not drawn, and the frame is the ship's alone, as with no boat
      served (items 3 and 5); and so as a static drawing, with no snapshot, the graph serving her
      `towed` false.
    So the view's bounds change at the snapshot that changes her place, and at no other: a step
    (B-7). A ship with no boat (a boat's own file) serves none and draws none.
    Old: a boat was drawn only where her file towed her, and the frame held her box in tow or not;
    no committed file towed one, so no committed ship drew a boat, in tow or not."""
    world = make_world(7, path, BOAT_SCENARIO)
    graph = queries.ship_graph(world.ship)
    boat = errands_boat(world.ship)
    if boat is None:
        snap = queries.snapshot(world)
        assert "boats" not in graph and "boats" not in snap
        (got,) = run_js(tmp_path, {"graph": graph, "snaps": [snap]}, BOAT_PLACES)
        assert got["boat"] == 0 and got["painter"] == []
        return
    snaps = [queries.snapshot(world)]
    put_in_tow(world.ship)
    snaps.append(queries.snapshot(world))
    world.dealings.boat = BoatState(away=True, boat_id=boat.id)
    snaps.append(queries.snapshot(world))
    world.dealings.boat = BoatState()
    take_aboard(world.ship)
    snaps.append(queries.snapshot(world))
    world.dealings.boat = BoatState(lost=True, boat_id=boat.id)
    snaps.append(queries.snapshot(world))
    places = [[b["place"] for b in s["boats"]] for s in snaps]
    assert places == [["aboard"], ["in_tow"], ["away"], ["aboard"], ["lost"]]
    (served,) = graph["boats"]
    assert served["id"] == boat.id and served["towed"] is False
    ship_alone = {k: x for k, x in graph.items() if k != "boats"}
    alone, alone_static = run_js(
        tmp_path, {"graph": ship_alone, "snaps": [snaps[0], None]}, BOAT_PLACES
    )
    got = run_js(tmp_path, {"graph": graph, "snaps": [*snaps, None]}, BOAT_PLACES)
    static = got.pop()
    in_tow = got.pop(1)
    for other in got:  # aboard, away, hoisted in again, lost
        assert other["boat"] == 0 and other["inside"] == 0 and other["painter"] == []
        assert other["frame"] == alone["frame"] and other["bounds"] == alone["bounds"]
    # a static drawing, with no snapshot: as the graph serves her, `towed` false, not drawn
    assert static["boat"] == 0 and static["painter"] == []
    assert static["frame"] == alone_static["frame"]
    assert static["bounds"] == alone_static["bounds"]
    assert in_tow["boat"] == 13  # five strips and a gunwale a side, and her transom
    assert in_tow["inside"] == 12  # the same strips and transom within, and her boards
    aft = _taffrail(graph)
    stem = aft[0] - TOWED_ASTERN_M
    (painter,) = in_tow["painter"]
    assert painter[0] == pytest.approx(aft, abs=1e-9)
    assert painter[1][0] == pytest.approx(stem, abs=1e-9)
    n = len(alone["frame"])
    assert in_tow["frame"][:n] == alone["frame"] and len(in_tow["frame"]) == n + 8
    xs = [p[0] for p in in_tow["frame"][n:]]
    assert min(xs) == pytest.approx(stem - served["length_m"]) and max(xs) == pytest.approx(stem)
    # her box astern widens the view on her beam: drawn smaller while she is in tow
    alone_w = alone["bounds"]["maxX"] - alone["bounds"]["minX"]
    assert in_tow["bounds"]["maxX"] - in_tow["bounds"]["minX"] > alone_w


@pytest.mark.parametrize("path", EVERY_SHIP)
def test_no_committed_file_tows_a_boat_so_none_is_drawn(path):
    """The guard: no committed file tows a boat, so the drawing draws none. Her graph serves her
    one boat, the one that stands for all (`_towed_entry`; Design-Package90-Boat.md §2.5, item
    1): her id, her name and her length, `towed` false; a static drawing draws a boat served
    `towed` alone (`towedBoatFigures`), and with a snapshot the drawing draws her by her served
    `place` (every ship's boat veered astern, and the static drawing, in the test above); a ship
    with no boat is served none. Old: no committed file's graph served `boats`, when the graph
    named towed boats alone; moved by the boat's build (the engine's `20afc0a5`, the lead naming
    this test alone to it). Today's files, old beside new, the same point for point."""
    from freesail import units
    from freesail.world.boats import errands_boat

    boat = errands_boat(make_ship(path))
    graph = graph_of(path)
    if boat is None:
        assert "boats" not in graph  # served none: the key absent, as before
        return
    length_m = units.feet_to_m(float(boat.length_ft))
    want = [{"id": boat.id, "name": boat.name, "towed": False, "length_m": length_m}]
    assert graph["boats"] == want
    assert not [b for b in graph["boats"] if b["towed"] and b["length_m"] > 0]


@needs_node
@pytest.mark.parametrize("path", [COASTGUARD_TARTANE, TARTANE])
def test_her_boat_veered_astern_is_drawn_astern_on_her_painter(tmp_path, path):
    """On the tartane's two files, her boat veered astern by order (`veer the boat astern`; she
    starts with it aboard, the owner's B-1), in a world at rest: drawn as the probe's is, her stem
    head TOWED_ASTERN_M abaft her taffrail, her 4.572 m abaft that, on the water, in her thirteen
    figures; the trader's watch of six veers her in 549 s. Moved, old beside new: old, her files
    as committed towed her from the start
    (`test_her_committed_files_boat_is_drawn_astern_on_her_painter`, before B-1)."""
    scenario = Scenario(wind_from_deg=0.0, wind_speed_kn=12.0, ship_heading_deg=90.0)
    world = make_world(7, path, scenario)
    said = world.submit("veer the boat astern")
    assert said.kind != "order.rejected", said.text
    world.run(600)
    graph, snap = queries.ship_graph(world.ship), queries.snapshot(world)
    assert snap["boats"] == [{"id": "boat", "in_tow": True, "place": "in_tow"}]
    got = run_js(tmp_path, {"graph": graph, "snap": snap}, BOAT_FIGURES)
    stem = _taffrail(graph)[0] - TOWED_ASTERN_M
    assert len(got["boat"]) == 13 and len(got["painter"]) == 1
    pts = [p for f in got["boat"] for p in f["pts"]]
    assert min(p[0] for p in pts) == pytest.approx(stem - 4.572, abs=1e-9)
    assert max(p[0] for p in pts) == pytest.approx(stem, abs=1e-9)
    assert min(p[2] for p in pts) == 0.0


# ---------------------------------------------------------------------------
# Package 90, V3's hash (the lead's nudges 88 and 106): a lateen peaked while served `shifting`
# ---------------------------------------------------------------------------

PEAKED = """
    return d.states.map(st => {
      const sk = P.buildSkeleton(d.graph, st);
      return Object.keys(sk.spars).filter(id => sk.spars[id].peaked)
        .map(id => d.graph.sails.find(s => (s.roles || {}).yard === id).id).sort();
    });
"""


@pytest.fixture(scope="module")
def xebec_tacked(tmp_path_factory):
    """The xebec probe settled under plain sail (seed 7, 15 kn, as `tests/test_lateen_whole.py`
    settles it), then tacked: the graph, and each twentieth second's snapshot over the tack, as
    the game serves them, with the sails it serves `shifting` then."""
    path = write_ship(_dipping(xebec_probe_doc()), tmp_path_factory.mktemp("xebec"), "xebec")
    scenario = Scenario(
        wind_from_deg=0.0,
        wind_speed_kn=15.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=292.5,
        ship_speed_kn=5.0,
    )
    world = make_world(7, str(path), scenario)
    world.submit("set plain sail")
    for i in range(900):
        if i % 120 == 0 and i > 300:
            world.submit("trim sails")
        world.tick()
    world.submit("tack ship")
    snaps = []
    for i in range(320):
        world.tick()
        if i % 20 == 19:
            snaps.append(queries.snapshot(world))
    served = [sorted(s["id"] for s in snap["sails"] if s.get("shifting")) for snap in snaps]
    return SimpleNamespace(graph=queries.ship_graph(world.ship), snaps=snaps, served=served)


@needs_node
def test_a_lateen_is_peaked_while_and_only_while_it_is_served_shifting_in_a_tack(
    tmp_path, xebec_tacked
):
    """The xebec probe tacked: at every twentieth second each whole lateen's yard is drawn peaked up
    its mast exactly while the game serves its sail `shifting` (its change round the mast in hand
    in the tack, `LateenChange`), and at none else. Old: none was drawn peaked in a tack, V1 reading
    only the shift by itself (`change_lateen`), each yard drawn brailed up under its yard aloft."""
    served = xebec_tacked.served
    assert any(served) and not all(served)
    assert any(len(s) == 3 for s in served) and any(len(s) == 1 for s in served)
    data = {"graph": xebec_tacked.graph, "states": xebec_tacked.snaps}
    assert run_js(tmp_path, data, PEAKED) == served


@needs_node
@pytest.mark.parametrize("served", [True, False], ids=["served", "not-served"])
def test_a_lateen_in_its_gear_is_peaked_by_the_served_key_and_not_by_the_work_in_hand(
    tmp_path, served
):
    """Drawn as served: the great lateen in its gear with its shift by itself in hand at another
    step than the shift (`change_lateen` at "brail"), served `shifting` or not, is peaked if and
    only if it is served so. Old: peaked whenever `change_lateen` was in hand and the sail in its
    gear, whatever the step."""
    data = lateen_by_the_wind("starboard", state=SailState.IN_THE_GEAR, side="starboard")
    data["snap"]["evolutions_in_progress"] = [
        {"id": "change_lateen", "subject": LATEEN, "step": "brail", "waiting": False}
    ]
    if served:
        next(s for s in data["snap"]["sails"] if s["id"] == LATEEN)["shifting"] = True
    got = run_js(tmp_path, {"graph": data["graph"], "states": [data["snap"]]}, PEAKED)
    assert got == [[LATEEN] if served else []]
