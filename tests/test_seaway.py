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
from test_ship_gl_depth import VIEW_SCRIPTS  # noqa: E402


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
    for name in VIEW_SCRIPTS:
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


# a ship's roll in the served sea with its trains and her motion as given, `turn` her heading
# from the wind sea's: over so many seconds, five looks a second, her heavier swings (the engine's
# measure) and the time of a whole roll; `key` another ship of the period and length asked
ROLLING = """([served, sea, swell, motion, turn, key, seconds]) => {
  const G = window.ShipGL, s = JSON.parse(JSON.stringify(served)), M = s.motion;
  for (const [name, [m, period]] of [["sea", sea], ["swell", swell]]) {
    const t = s.trains[name];
    t.m = t.m_to = m; t.period_s = t.period_to = period; t.from = t.from_to = s.trains.sea.from;
  }
  M.roll_deg = M.roll_deg_to = motion[0]; M.roll_period_s = M.roll_period_s_to = motion[1];
  const h = s.trains.sea.from + turn, sw = G.seawayOf(s, h, 2), n = seconds * 5;
  let was = null, crossed = 0, square = 0;
  for (let i = 0; i < n; i++) {
    const t = s.tick + i / 5;
    const o = key && {at: [300, 100], heading: 0, rollS: motion[1], lengthM: s.length_m,
      speed: 2, key};
    const r = (o ? G.ridingAt(sw, o, t) : G.seawayAt(sw, t)).roll * 180 / Math.PI;
    if (was !== null && was * r < 0) crossed++;
    was = r; square += r * r;
  }
  return {size: 1.27 * 2 * Math.sqrt(square / n), period: 2 * seconds / crossed};
}"""
BEAM, BOW, QUARTER = math.pi / 2, 0.2 * math.pi, 0.8 * math.pi
SHORT_SEAS = {
    "a calm": ((0.05, 1.5), (0.3, 3.4)),
    "a wind sea of a metre": ((1.0, 4.0), (0.0, 6.0)),
}


@pytest.mark.parametrize("turn", [BEAM, BOW, QUARTER], ids=["beam", "bow", "quarter"])
@pytest.mark.parametrize("own", [9.8, 8.2, 7.1, 4.4], ids=["a 74", "frigate", "brig", "cutter"])
def test_in_a_short_sea_a_ship_rolls_at_her_own_pace_and_the_engines_size(
    gl_harness, served_run, own, turn
):
    """The owner, 31 December 2026: "every ship rolls very quickly and constantly, in almost any
    sea", and in a calm "as if at high time compression, even at 1x". Her roll was a swing for
    each wave at that wave's pace, scaled up to the engine's size: a frigate's of 8.2 seconds went
    over and back in 0.7 to 4. Her period and her heavier swings are the engine's now, each
    within a tenth, for our ship and for one in sight."""
    for name, (sea, swell) in SHORT_SEAS.items():
        for key in (None, "sail-9e0f69dc"):
            args = [served_run[-1], sea, swell, [3.0, own], turn, key, 3600]
            got = gl_harness.evaluate(ROLLING, args)
            assert got["period"] == pytest.approx(own, rel=0.1), (name, key, got)
            if key is None or turn == BEAM:
                assert got["size"] == pytest.approx(3.0, rel=0.1), (name, key, got)
    assert not gl_harness.errors


@pytest.mark.parametrize("own", [8.2, 4.4], ids=["frigate", "cutter"])
def test_with_a_long_swell_she_goes_as_one_sees_it_go_under_her(gl_harness, served_run, own):
    """A swell of twelve seconds, longer than her own roll: she goes with it, and is not drawn
    swinging against the water under her; and in a gale the frigate's roll is near her own."""
    args = [served_run[-1], (0.0, 4.0), (2.0, 12.0), [3.0, own], BEAM, None, 3600]
    got = gl_harness.evaluate(ROLLING, args)
    assert 10.5 < got["period"] < 13.0 and got["size"] == pytest.approx(3.0, rel=0.1), got
    if own == 8.2:
        args[1:4] = [(5.0, 8.9), (0.0, 9.0), [22.0, own]]
        got = gl_harness.evaluate(ROLLING, args)
        assert got["period"] == pytest.approx(own, rel=0.1), got
        assert got["size"] == pytest.approx(22.0, rel=0.1), got


SWINGS = """([sea, at, periods, keys]) => {
  const G = window.ShipGL, out = {};
  for (const T of periods) for (const key of keys) {
    const s = JSON.parse(JSON.stringify(sea));
    s.tick = at; s.motion.roll_deg = s.motion.roll_deg_to = 3;
    s.motion.roll_period_s = s.motion.roll_period_s_to = T;
    const sw = G.seawayOf(s, 0, 0);
    const o = {at: [0, 0], heading: 0, rollS: T, lengthM: s.length_m, speed: 0, key};
    out[T + " " + key] = [...Array(600).keys()].map(i =>
      (key ? G.ridingAt(sw, o, at + i / 5) : G.seawayAt(sw, at + i / 5)).roll * 180 / Math.PI);
  }
  return out;
}"""


def test_her_swings_are_smooth_her_own_and_the_same_on_every_page(gl_harness, served_run):
    """Eleven days into a game: no two ships alike swing in step; a period told anew a thousandth
    longer moves her by little and does not start her swing afresh; and nothing jumps from one
    look to the next, a fifth of a second on."""
    keys = [None, "sail-9e0f69dc", "sail-41b07ace"]
    args = [served_run[-1], 950_000, [8.2, 8.2082], keys]
    got = gl_harness.evaluate(SWINGS, args)
    assert got == gl_harness.evaluate(SWINGS, args)
    ours, one, other = (got[f"8.2 {'null' if k is None else k}"] for k in keys)
    for a, b in ((ours, one), (ours, other), (one, other)):
        assert max(abs(x - y) for x, y in zip(a, b, strict=True)) > 1.0
    after = got["8.2082 null"]
    assert max(abs(x - y) for x, y in zip(ours, after, strict=True)) < 0.15
    for a in (ours, one, other):
        assert max(abs(x - y) for x, y in zip(a, a[1:], strict=False)) < 0.9


NAMED = """([sea, side, which, starts]) => {
  const G = window.ShipGL, sw = G.seawayOf(sea, 0, 0);
  return starts.map(t => ({t, r: G.nextRoll(sw, t, side, which), period: sw.rollS}));
}"""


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


# her snapshot taken again with a swell on her beam that rolls her, and the page's own draw of her
# watched for the heel it is given: that, her heel as served, and her roll in that sea
HER_HEEL = """() => {
  const A = window.FreeSailApp, G = window.ShipGL, render = G.render, given = [];
  const s = JSON.parse(JSON.stringify(A.state.snapshot)), T = s.seaway.trains;
  Object.assign(T.swell, {m: 2, m_to: 2, period_s: 11, period_to: 11,
                          from: s.ship.heading + 1.5, from_to: s.ship.heading + 1.5});
  Object.assign(s.seaway.motion, {roll_deg: 14, roll_deg_to: 14});
  G.render = function (canvas, skeleton, facing, heel) {
    given.push(heel);
    return render.apply(this, arguments);
  };
  try { A.take(s); A.drawShip(); } finally { G.render = render; }
  const speed = (s.ship.speed_through_water || 0) * 1852 / 3600;
  const sw = G.seawayOf(s.seaway, s.ship.heading, speed);
  return {given: given, heel: s.ship.heel, roll: G.seawayAt(sw, s.tick).roll};
}"""


def test_the_page_draws_her_with_her_roll_upon_her_heel(gl_browser, gl_game):
    """The view's reader (VERDICT-47): her hull drawn by her served heel alone was caught by no
    test, and what other ships make, placed with her roll, would part from her."""
    pg = open_page(gl_browser, gl_game, "?view=webgl")
    try:
        got = pg.evaluate(HER_HEEL)
        assert got["given"] and abs(got["roll"]) > 0.01, got
        assert got["given"][-1] == pytest.approx(got["heel"] + got["roll"], abs=1e-9)
        assert not pg.errors
    finally:
        pg.close()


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
