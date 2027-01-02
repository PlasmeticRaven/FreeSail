"""Who of the ships in sight a model's picture is said to have (`whatIsSeen`, client/painter.js; the
lead's nudge 551, on the view's reader's verdict 19), piece by piece and with no browser.

The page's own function, run in Node on a drawn world of rectangles: a sky, a coast, the ships in
sight and the ship herself before them all. It asks for its drawings as it does of the view.

- **A ship who stands clear is in the picture** however small, if she can be made out at all: four
  fifths of her show, and nothing else touches her. One who touches another ship, or our own gear,
  is taken for a part of it until she is large, and sooner told from our own gear.
- **Each who is not in it is told why:** another ship, the ship herself, the land, or too faint. One
  who shows against the land and is only faint is not hidden by it.
- **What was told in time is told, and is true:** with the time for any number of drawings, each
  ship is told as she is with all the time, or as one there was not the time to look for.

Skipped cleanly where Node is not installed.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

CLIENT = Path(__file__).resolve().parents[1] / "client"
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="Node is not installed")

# A picture 400 by 100 seen level along x by a lens as high as it is far: a thing at a distance d,
# y to the right and z up, falls at (200 + 50 y / d, 50 - 50 z / d). Each thing a flat rectangle
# {d, y: [from, to], z: [from, to], c (its colour)}, the farthest drawn first.
WORLD = """
const root = {}; global.window = root;
for (const f of ["units.js", "projection.js", "painter.js"]) {
  (0, eval)(require("fs").readFileSync(process.argv[1] + "/" + f, "utf8"));
}
const told = [], W = 400, H = 100, SKY = 200;
for (const p of JSON.parse(process.argv[2])) {
  const cam = { eye: [0, 0, 0], F: [1, 0, 0], R: [0, 1, 0], U: [0, 0, 1], fov: Math.PI / 2 };
  const ships = p.ships.map((s, i) => Object.assign({ n: i, at: [s.d, 0, 0], skeleton: { frame:
    [[0, s.y[0], s.z[0]], [0, s.y[1], s.z[1]]] } }, s));
  let drawn = 0;
  const drawnWith = (others, bare, noLand) => {
    drawn++;
    const px = new Uint8Array(W * H * 4).fill(SKY);
    const things = others.concat(noLand ? [] : p.land || [], bare ? [] : p.hers || []);
    things.sort((a, b) => b.d - a.d).forEach((s) => {
      const x = s.y.map((v) => Math.round(W / 2 + (50 * v) / s.d));
      const y = s.z.map((v) => Math.round(H / 2 - (50 * v) / s.d));
      for (let j = Math.max(0, y[1]); j < Math.min(H, y[0]); j++) {
        for (let i = Math.max(0, x[0]); i < Math.min(W, x[1]); i++) {
          const at = 4 * (j * W + i);
          px.fill(s.c, at, at + 3);
        }
      }
    });
    return px;
  };
  const left = () => p.most === undefined || drawn < p.most;
  const got = root.FreeSailPainter.whatIsSeen(ships, cam, W, H, drawnWith, left);
  const by = {};
  for (const k of Object.keys(got)) if (k !== "strong") got[k].forEach((o) => { by[o.n] = k; });
  told.push({ by: ships.map((o) => by[o.n]), strong: got.strong, drawn: drawn });
}
process.stdout.write(JSON.stringify(told));
"""


def _told(*scenes: dict) -> list[dict]:
    got = subprocess.run(
        # from the client's own folder, where a file of it finds the one it needs (`require`)
        [NODE, "-e", WORLD, str(CLIENT), json.dumps(scenes)],
        cwd=CLIENT,
        capture_output=True,
        text=True,
    )
    assert got.returncode == 0, got.stderr[-2000:]
    return json.loads(got.stdout)


def _ship(d: float, y: float, wide: float, high: float, c: int) -> dict:
    """A ship `d` off, her middle `y` pixels right of the picture's, `wide` by `high` pixels, of
    the colour `c` (the sky's is 200)."""
    k = d / 50
    return {"d": d, "y": [(y - wide / 2) * k, (y + wide / 2) * k], "z": [0, high * k], "c": c}


# 10 by 10 pixels: of a colour 20 off the sky's her mark is 40,000; 9 off, 8,100; 4 off, nothing
PLAIN, FAINT, GHOST = 180, 191, 196


def test_a_ship_standing_clear_is_in_it_and_one_who_touches_another_is_not():
    """Old: one line for all, 20,000: a ship of 8,100 standing clear was "so small or so faint",
    and one of 360,000 in among a 74's spars was in the picture. Blind, the first is found and the
    second taken for a sail of the 74's."""
    wall = _ship(500, 63, 20, 40, 60)  # a near ship, from 53 to 73 pixels right
    clear = _ship(3000, -60, 10, 10, FAINT)
    sliver = _ship(3000, 56, 16, 40, 140)  # all but 5 pixels of her 16 behind the near ship
    touching = _ship(3000, 48, 10, 10, 140)
    apart = _ship(3000, 44, 10, 10, 140)  # four pixels clear of her
    in_front = _ship(400, 56, 16, 10, 140)  # before the near ship and beside her, nothing hidden
    large = _ship(3000, 40, 26, 22, 140)  # touching, and too large to be anything of hers
    scenes = [{"ships": [wall, clear, q]} for q in (sliver, touching, apart, in_front, large)]
    got = _told(*scenes, {"ships": [sliver]})
    assert [g["by"] for g in got[:-1]] == [
        ["seen", "seen", as_] for as_ in ("behind", "against", "seen", "against", "seen")
    ], got
    assert got[0]["strong"][1:] == [8100, 3600 * 5 * 40]
    assert got[1]["strong"][2] == got[2]["strong"][2] == 360_000
    assert got[4]["strong"][2] == 2_059_200
    assert got[-1]["by"] == ["seen"]


def test_of_two_who_touch_and_are_neither_large_the_plainer_is_in_it():
    """A brig and a 74 far off in one another's sails, seen as one ship: one is in the picture, and
    the other is not told from her. (Written first without this, the page had neither.)"""
    near, far = _ship(2000, 0, 20, 14, 140), _ship(3000, 12, 16, 14, 150)
    beside, small = _ship(3000, 40, 12, 14, 140), _ship(4000, 50, 6, 6, 150)
    scenes = [near, far], [far, near], [near, far, beside, small]
    assert [g["by"] for g in _told(*({"ships": q} for q in scenes))] == [
        ["seen", "behind"],
        ["behind", "seen"],
        ["seen", "behind", "seen", "against"],
    ]


def test_a_ship_touching_our_own_gear_is_in_it_sooner_than_one_touching_another_ship():
    """Our own gear is known for ours: the brig close by our main topmast is plain, where the same
    mark against another ship is taken for a sail of hers."""
    rail = [{"d": 10, "y": [-40, 40], "z": [-9, -0.4], "c": 40}]  # all across, 2 pixels under
    small, fair, large = (_ship(3000, y, 10, 10, c) for y, c in ((-60, PLAIN), (0, 120), (60, 40)))
    (got,) = _told({"ships": [small, fair, large], "hers": rail})
    assert got["strong"] == [40_000, 640_000, 2_560_000]
    assert got["by"] == ["against", "seen", "seen"]
    wall = _ship(500, 15, 20, 40, 60)  # beside the fair one
    (got,) = _told({"ships": [wall, small, fair, large]})
    assert got["by"] == ["seen", "seen", "against", "seen"]
    (got,) = _told({"ships": [wall, small, fair, large], "hers": rail})
    assert got["by"] == ["seen", "against", "against", "seen"]


def test_each_who_is_not_in_it_is_told_why():
    hers = [{"d": 10, "y": [10, 14], "z": [-9, 9], "c": 40}]  # from 50 to 70 pixels right
    land = [{"d": 9000, "y": [-34200, -9000], "z": [0, 3600], "c": 186}]  # 190 to 50 left, 20 high
    ships = [
        _ship(600, 100, 30, 40, 50),  # a near ship, seen
        _ship(5000, 100, 10, 10, PLAIN),  # behind her
        _ship(5000, 60, 10, 10, PLAIN),  # behind the ship herself
        _ship(12000, -100, 10, 10, PLAIN),  # beyond the land
        _ship(5000, -75, 10, 10, 190),  # before the land, four levels off its colour: faint
        _ship(5000, -125, 10, 10, 150),  # before the land, and plain
        _ship(5000, -160, 10, 10, GHOST),  # faint on the sky, and plain before the land
        _ship(5000, -85, 10, 10, 185),  # before the land, one level off its colour: not hidden
        _ship(5000, 20, 10, 10, GHOST),  # clear, and too faint
        _ship(12000, -140, 10, 30, PLAIN),  # beyond the land, a third of her over it, and plain
        _ship(12000, -180, 10, 30, FAINT),  # and one who is not
        _ship(5000, 40, 4, 4, 175),  # a speck
        _ship(5000, 300, 10, 10, PLAIN),  # out of the frame
    ]
    (got,) = _told({"ships": ships, "hers": hers, "land": land})
    out = [
        "seen",
        "behind",
        "hidden",
        "land",
        "far",
        "seen",
        "seen",
        "far",
        "far",
        "seen",
        "land",
        "far",
        None,
    ]
    assert got["by"] == out, got


@pytest.mark.parametrize("far", [False, True])
def test_what_is_told_in_time_is_what_would_be_told_with_all_the_time(far):
    """Old: a telling cut short threw away what it had told, and claimed nothing of any ship."""
    hers = [{"d": 10, "y": [10, 14], "z": [-9, 9], "c": 40}]
    ships = [_ship(600, -20, 30, 40, 50), _ship(700, -35, 30, 40, 90), _ship(800, 60, 16, 40, 90)]
    ships += [_ship(900 + 100 * n, 100 + 9 * n, 14, 14, 120) for n in range(4)]
    ships += [_ship(4000, -20, 8, 8, PLAIN), _ship(5000, 20, 10, 10, FAINT if far else GHOST)]
    ships += [_ship(2000, -120, 10, 10, 140), _ship(3000, -107, 16, 14, 140)]
    (whole,) = _told({"ships": ships, "hers": hers})
    assert set(whole["by"]) >= {"seen", "behind", "hidden"} and "untold" not in whole["by"]
    cut = _told(*({"ships": ships, "hers": hers, "most": n} for n in range(whole["drawn"] + 1)))
    known = []
    for n, got in enumerate(cut):
        assert got["drawn"] <= n
        pairs = list(zip(got["by"], whole["by"], strict=True))
        assert all(told in ("untold", true) for told, true in pairs), (n, pairs)
        known.append(sum(told != "untold" for told, _ in pairs))
    assert known == sorted(known) and known[0] == 0 and known[-1] == len(ships), known
    assert len(set(known)) > 4, known  # told ship by ship, and not all or none
