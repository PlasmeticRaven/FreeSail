"""Package 135, step 8 (docs/design/Plan-Package135-Steps.md, "Step 8: the seaway as the pilot
drew it"): the seaway served (`freesail/api/viewer_sea.py`, the snapshot's `seaway`) and drawn by
the page (`client/shipgl.js`).

- **No jump between snapshots** (the owner's V-g36; the pilot's sea check made a test): the
  view's own code carries each served seaway on to the next snapshot's tick, and finds each wave
  where the next snapshot serves it, while the sea builds and eases.
- **The same sea in a stream and in none:** carried by her way through the water, never by her
  way over the ground.
- **The rounds on the named roll** (V-g29, the lead's ruling (A)): no later than the roll's wait
  after the served moment, worked from the served state alone, so a fresh page places them alike.
- **The payload:** her way through the water and the waves' phases modulo a turn; no seed, no
  sums, nothing of her way over the ground.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import pytest

from freesail.api import queries, viewer_sea
from freesail.world.scenarios import begin, load_scenario, make_scenario_world

sync_api = pytest.importorskip("playwright.sync_api", reason="Playwright is not installed")
from test_ship_gl import CLIENT, HARNESS, chromium, held_game, open_page  # noqa: E402


@pytest.fixture(scope="module")
def gl_browser():
    """test_ship_gl.py's Chromium."""
    yield from chromium()


@pytest.fixture(scope="module")
def gl_harness(gl_browser):
    """A blank page with the view's scripts (test_ship_gl.py's harness)."""
    pg = gl_browser.new_page(viewport={"width": 960, "height": 600})
    errors: list[str] = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.set_content(HARNESS)
    for name in ("units.js", "projection.js", "shipview.js", "shipgl.js"):
        pg.add_script_tag(path=str(CLIENT / name))
    pg.errors = errors  # type: ignore[attr-defined]
    yield pg
    pg.close()


ROOT = Path(__file__).resolve().parents[1]
POSE_1 = ROOT / "tests" / "fixtures" / "pose1-cartagena.yaml"


def _pose(water: tuple[float, float] | None = None):
    sf = load_scenario(str(POSE_1))
    w = make_scenario_world(sf)
    begin(w, sf)
    if water is not None:
        # the tide taken away and the water given a stream of its own (east, north, m/s)
        w.tide = None
        w.ship.extra["water"] = water
    return w


@pytest.fixture(scope="module")
def served_run():
    """Pose 1 sailed 600 s, the seaway served every 10 s and at 1 s apart, as a page is."""
    w = _pose()
    out = []
    for i in range(60):
        w.run(10 if i % 2 else 1)
        out.append(queries.snapshot(w)["seaway"])
    return out


def test_the_seaway_serves_her_way_through_the_water_and_no_seed_or_sum(served_run):
    w = _pose()
    w.run(30)
    sea = queries.snapshot(w)["seaway"]
    assert set(sea) == {"tick", "trains", "waves", "motion", "way", "length_m", "roll_doctrine"}
    for tr in sea["trains"].values():
        assert set(tr) == {"m", "m_to", "period_s", "period_to", "from", "from_to", "ease_s"}
    for wv in sea["waves"]:
        assert set(wv) == {"train", "c", "d", "a1", "ph"} and 0.0 <= wv["ph"] < 2 * math.pi
    assert sea["way"] == pytest.approx(list(viewer_sea.water_way(w.ship)), abs=1e-6)
    text = json.dumps(sea)
    for word in ("seed", "omega", '"p"', '"q"', "run", "ground", "lat", "lon"):
        assert word not in text, word
    assert str(w.seed) not in [str(v) for v in sea.values()]


def test_in_a_stream_the_sea_is_the_same_and_carried_by_her_way_through_the_water():
    """Two of pose 1, the tide taken off both, one in still water and one in a stream of two
    knots. The wind blows over the ground, so the stream changes the wind she feels and her way
    through the water a little; the trains served are the same in each, and each snapshot serves
    her way through the water, never her way over the ground (which the stream would add)."""
    still, running = _pose((0.0, 0.0)), _pose((0.9, 0.5))
    for _ in range(6):
        still.run(50)
        running.run(50)
        a, b = queries.snapshot(still)["seaway"], queries.snapshot(running)["seaway"]
        assert a["trains"] == b["trains"]
        for w, sea in ((still, a), (running, b)):
            assert sea["way"] == pytest.approx(list(viewer_sea.water_way(w.ship)), abs=1e-6)
    assert still.position.lat_deg != running.position.lat_deg


def _changing_sea() -> list[dict]:
    """The server's own carry (`viewer_sea.SeaCarry`) fed a sea that changes: steady, then the
    wind sea doubled, its period lengthened two seconds and its bearing turned thirty degrees,
    and a swell raised across it; snapshots 1 s and 10 s apart, her way changing."""
    base = {
        "sea_m": 1.0,
        "sea_from": 0.2,
        "sea_period_s": 4.5,
        "swell_m": 0.0,
        "swell_from": 3.0,
        "swell_period_s": 9.0,
        "roll_deg": 2.0,
        "heave_m": 0.2,
        "roll_period_s": 8.2,
    }
    changed = {**base, "sea_m": 2.0, "sea_period_s": 6.5, "sea_from": 0.2 + math.radians(30)}
    changed.update(swell_m=1.2, roll_deg=4.0, heave_m=0.5)
    carry, out, tick = viewer_sea.SeaCarry(1805), [], 1000
    for k in range(40):
        served = base if k < 3 else changed
        way = (1.2 * math.cos(0.01 * k), 1.0 + 0.02 * k)
        tick += 1 if k % 2 else 10
        out.append(dict(carry.at(tick, served, way)))
    return out


# the view's own carry, from one served seaway to the next's tick: each wave's phase and height
CARRIED = """([a, b]) => {
  const G = window.ShipGL;
  const swa = G.seawayOf(a, 0, 0), swb = G.seawayOf(b, 0, 0);
  if (!swa || !swb) return null;
  const sa = G.stateAt(swa, b.tick), sb = G.stateAt(swb, b.tick);
  return sa.waves.map((w, i) => ({
    dph: Math.abs(Math.atan2(Math.sin(w.ph - sb.waves[i].ph), Math.cos(w.ph - sb.waves[i].ph))),
    da: Math.abs(w.a - sb.waves[i].a),
  }));
}"""


@pytest.mark.parametrize(
    "which", ["pose 1", "pose 1 in a stream", "a changing sea", "aboard another"]
)
def test_no_wave_jumps_between_snapshots(gl_harness, served_run, which):
    """The pilot's sea check (V-g36): from each served seaway the view's own code carries every
    wave on to the next snapshot's tick, 1 s or 10 s on, and finds it where that snapshot serves
    it: its phase within a ten-thousandth of a turn, its height within a tenth of a millimetre
    (the served figures' own rounding). In pose 1 as sailed; in it with a stream of two knots,
    where a sea carried by her way over the ground would jump; in a changing sea, eased; and aboard
    another ship than the game's first (carried fault 260)."""
    if which == "pose 1":
        run = served_run
    elif which == "a changing sea":
        run = _changing_sea()
        eased = [abs(s["trains"]["sea"]["m_to"] - s["trains"]["sea"]["m"]) for s in run]
        assert max(eased) > 0.5, "the sea eases within the run"
    else:
        w, run = _pose((0.9, 0.5) if which == "pose 1 in a stream" else None), []
        if which == "aboard another":
            w.run(61)
            w.follow("Two Brothers")
            assert w.sea is None, "her own World keeps no sea"
        for i in range(30):
            w.run(10 if i % 2 else 1)
            run.append(queries.snapshot(w)["seaway"])
    worst = [0.0, 0.0]
    for a, b in zip(run, run[1:], strict=False):
        got = gl_harness.evaluate(CARRIED, [a, b])
        assert got, (a["tick"], b["tick"])
        worst = [
            max(worst[0], max(g["dph"] for g in got)),
            max(worst[1], max(g["da"] for g in got)),
        ]
    assert worst[0] < 2 * math.pi * 1e-4 and worst[1] < 1e-4, worst
    assert not gl_harness.errors


NAMED = """([sea, side, which, starts]) => {
  const G = window.ShipGL, sw = G.seawayOf(sea, 0, 0);
  return starts.map(t => ({t, r: G.nextRoll(sw, t, side, which), period: sw.rollS}));
}"""


# her roll as drawn over two minutes: its greatest, in degrees
ROLLED = """([sea]) => {
  const G = window.ShipGL, sw = G.seawayOf(sea, 0, 1);
  let most = 0;
  for (let i = 0; i < 2400; i++) {
    most = Math.max(most, Math.abs(G.seawayAt(sw, sea.tick + i / 20).roll));
  }
  return (most * 180) / Math.PI;
}"""


@pytest.mark.parametrize(
    "sea_m, sea_s, swell_m, swell_s, roll_deg, least, most",
    [
        # the near calm of the owner's game: ripples of half a foot's length and a swell of
        # fifteen metres, which lift both sides of a frigate at once
        (0.011, 0.41, 0.272, 3.13, 0.618, 0.0, 0.35),
        # a moderate sea, long beside her beam: her roll is the engine's, as it was
        (1.0, 5.0, 1.2, 8.0, 6.0, 5.0, 8.0),
    ],
    ids=("a calm's ripples", "a moderate sea"),
)
def test_a_wave_short_beside_her_beam_does_not_shake_her(
    gl_harness, served_run, sea_m, sea_s, swell_m, swell_s, roll_deg, least, most
):
    """The owner, 27 December 2026: "my ships is wiggling back and forth from level rapidly". The
    view rolled her to the slope of every wave, however short: three quarters of a degree each
    two and a half seconds in a calm, where her own roll takes over eight."""
    sea = json.loads(json.dumps(served_run[-1]))
    trains = {"sea": (sea_m, sea_s), "swell": (swell_m, swell_s)}
    for name, (m, period) in trains.items():
        sea["trains"].setdefault(name, dict(next(iter(sea["trains"].values()))))
        sea["trains"][name].update(m=m, m_to=m, period_s=period, period_to=period)
    sea["motion"].update(roll_deg=roll_deg, roll_deg_to=roll_deg)
    assert least <= gl_harness.evaluate(ROLLED, [sea]) <= most


def test_a_round_on_the_named_roll_waits_no_longer_than_the_roll(gl_harness, served_run):
    """The named roll (V-g29) from each served moment, each side, down and up: found within one
    and a half of her roll periods and half a period more, never before the moment, and the
    same from the same served state, as a fresh page finds it."""
    sea = served_run[-1]
    starts = [sea["tick"] + k * 0.7 for k in range(20)]
    for side in (1, -1):
        for which in ("down", "up"):
            got = gl_harness.evaluate(NAMED, [sea, side, which, starts])
            again = gl_harness.evaluate(NAMED, [sea, side, which, starts])
            assert got == again
            found = [g for g in got if g["r"] is not None]
            assert len(found) >= 15, (side, which, got)
            for g in found:
                assert g["t"] <= g["r"] <= g["t"] + 2.0 * g["period"], g


@pytest.fixture(scope="module")
def gl_game(tmp_path_factory):
    """test_ship_gl.py's game, served and held (the frigate off Falmouth, with the sea)."""
    yield from held_game(tmp_path_factory.mktemp("seaway"))


# her snapshot taken again with the order to fire on the down roll and a round of her first
# starboard gun served at its tick; the rounds as the view then holds them
ON_THE_ROLL = """() => {
  const A = window.FreeSailApp, s = JSON.parse(JSON.stringify(A.state.snapshot));
  const gun = A.state.ship.guns.filter(g => g.side === "starboard")[0].id;
  s.seaway.roll_doctrine = "down";
  s.rounds = [{gun: gun, tick: s.tick, moment: 0}];
  A.take(s);
  A.drawShip();
  return {rounds: A.roundsDrawn(), period: s.seaway.motion.roll_period_s, tick: s.tick};
}"""


def test_her_round_is_drawn_on_the_named_roll_alike_on_a_fresh_page(gl_browser, gl_game):
    """With the order to fire on the down roll served, a round of her battery's is drawn at her
    next down roll on its side: never before its served moment, no later than the roll's wait,
    and at the same moment on a second page given the same snapshot (V-g29, the lead's ruling
    (A)). The game's tick for it is as served."""
    got = []
    for _ in range(2):
        pg = open_page(gl_browser, gl_game, "?view=webgl")
        try:
            assert pg.evaluate("() => !!window.FreeSailApp.state.snapshot.seaway")
            got.append(pg.evaluate(ON_THE_ROLL))
            assert not pg.errors
        finally:
            pg.close()
    (r,) = got[0]["rounds"]
    assert r["rolled"] == "down" and r["base"] == got[0]["tick"]
    assert r["base"] <= r["tick"] <= r["base"] + 2.0 * got[0]["period"], r
    assert got[1]["rounds"] == got[0]["rounds"]
