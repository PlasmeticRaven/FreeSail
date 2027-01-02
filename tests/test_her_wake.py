"""Where she meets the water (package 135, the frigate's trial, step 3;
docs/design/Plan-Package135-Frigate.md; `client/water.js`, `ShipGL`'s `waterPass`).

- **Her road** is the way she has come through the water, kept by the game for every second of it
  (`freesail/physics/her_wake.py`) and served with her: through a wear it is her own track, less the
  stream's; in no save; for no other ship; and nothing of her place is in it.
- **The view** reckons it from her snapshot alone and keeps nothing: in her own axes, between two
  snapshots and a little before the last, to windward of her as she makes leeway, ageing while she
  lies still, its foam still in the water. Where it is not known it goes no farther astern than a
  straight line is sure of, and it dies away there. (The model's picture beside a page that has
  watched her is in `test_picture_gl.py`.)
- **Her waterline** is where the water reaches, heeled and with her bow wave up her flare: wider on
  the lee bow than on the weather one.
- **The drawing**: no way on, no wave and no foam, the sea as it was to the last pixel; with way on,
  white water at her bows and astern of her; her side darker where it is wet and no higher.
- **Every ship** has it from her lines alone; an open boat has none of it.
"""

from __future__ import annotations

import base64
import math
import pickletools
from collections import Counter
from itertools import pairwise
from typing import Any

import numpy as np
import pytest
from test_inside import _guns
from test_rigging import FRIGATE, _files, _node, needs_node
from test_ship_gl_depth import CLIENT, VIEW_SCRIPTS, _sails_set

HEADER = "const W = require(d.water), rad = Math.PI / 180;\n"


def _road(tmp_path, body: str, **extra):
    return _node(tmp_path, {"water": str(CLIENT / "water.js"), **extra}, HEADER + body)


def _wearing(water: tuple[float, float] = (0.0, 0.0), order: str = "wear ship") -> Any:
    """The frigate under plain sail in a stream of `water` (east, north, m/s), just told `order`."""
    from test_seaway import _pose

    w = _pose(water)
    w.submit("set plain sail")
    w.run(1500)
    w.submit(order)
    return w


def test_the_game_keeps_the_way_she_has_come_through_the_water_and_not_over_the_ground():
    """A wear in a stream of two knots: each point served is where she was, by the integrator's own
    track less the stream's (measured: within a metre)."""
    from freesail.api import queries

    east, north = water = (0.9, 0.5)
    w = _wearing(water)
    began, track = w.clock.tick, {}
    for t in range(1, 121):
        w.run(1)
        d = w.ship.dyn
        track[w.clock.tick] = (d.y - north * t, d.x - east * t)
        if t not in (40, 80, 120):
            continue
        snap = queries.snapshot(w)
        wake, here = snap["wake"], track[w.clock.tick]
        assert set(wake) == {"run", "at", "road"} and len(wake["road"]) == 70
        ages = [p[0] for p in wake["road"]]
        assert ages == sorted(ages) and ages[0] < 5
        for age, n, e, _v in wake["road"]:
            whole = math.floor(w.clock.tick - age)
            if whole <= began:
                continue
            f = w.clock.tick - age - whole
            was = [a + (b - a) * f for a, b in zip(track[whole], track[whole + 1], strict=True)]
            assert math.hypot(n - was[0] + here[0], e - was[1] + here[1]) < 1.5, (t, age)
        steps = [math.hypot(b[1] - a[1], b[2] - a[2]) for a, b in pairwise(wake["road"])]
        assert min(steps) > 4.9 and max(steps) < 5.1
    h, (_, n, e, _) = snap["ship"]["heading"], wake["road"][-1]
    assert -n * math.sin(h) + e * math.cos(h) > 200, "she came from broad on her beam"


def test_her_road_is_in_no_save_and_is_served_for_her_alone(tmp_path):
    """A game taken up again knows nothing of the way she came, and begins; the brig in sight of
    her is served with none."""
    from test_seaway import _pose

    from freesail.api import queries
    from freesail.core import replay

    w = _pose()
    w.run(120)
    snap = queries.snapshot(w)
    assert len(snap["wake"]["road"]) > 30 and snap["ships"]
    assert all("wake" not in s for s in snap["ships"])
    _, again = replay.read_checkpoint(replay.write_checkpoint(w, tmp_path / "her.checkpoint"))
    assert "wake" not in queries.snapshot(again)
    again.run(10)
    assert queries.snapshot(again)["wake"]["road"][-1][0] == 9, "from its first second on"


def test_no_two_runs_of_a_game_differ_by_her_road(monkeypatch):
    """It is written by the World's second and read by the snapshot alone, and its key is the ship
    herself, by what she is and not by her name. So a game has the same logs, save and motion, and
    the same figures and words in its checkpoint, with the call in its second as without; a
    checkpoint's bytes are the same with the map full and empty; and a copy of a game, worked turn
    about with it in one process, has a ship of its own and begins a road of its own, each game's
    as it is alone."""
    from test_boarding_checkpoint import digests
    from test_seaway import _pose

    from freesail.api import queries
    from freesail.core import replay
    from freesail.physics import her_wake

    def game() -> Any:
        w = _pose()
        w.run(60)
        w.submit("wear ship")
        w.run(60)
        return w

    def state(w: Any) -> Any:
        save = w.save()
        salt = save.pop("sail_salt")  # each game's own, drawn at random as it begins
        return digests(w), save, [vars(h.ship.dyn) for h in w.hulls.values()], held(w, salt)

    def held(w: Any, salt: str) -> Any:
        """Every figure and every word a checkpoint of it holds (its bytes lie otherwise in two
        games alike, by what is shared in the one and not in the other)."""
        figures, words = Counter(), set()
        for _, arg, _ in pickletools.genops(replay.checkpoint_bytes(w)):
            if isinstance(arg, float):
                figures[arg] += 1
            elif isinstance(arg, str) and salt not in arg:
                words.add(arg)
        return figures, words

    def road(w: Any) -> Any:
        return queries.snapshot(w).get("wake")

    kept, alone = game(), game()
    with monkeypatch.context() as m:
        m.setattr(her_wake, "keep", lambda ship, tick: None)
        bare = game()
        bare.run(30)
    full = replay.checkpoint_bytes(kept)
    with monkeypatch.context() as m:
        m.setattr(her_wake, "_KEPT", type(her_wake._KEPT)())
        assert replay.checkpoint_bytes(kept) == full
    copied = replay.trial_copy(kept)
    assert copied.ship is not kept.ship and road(copied) is None and road(kept) is not None
    for _ in range(30):
        kept.run(1)
        copied.run(1)
    alone.run(30)
    assert road(kept) == road(alone) and len(road(copied)["road"]) < len(road(kept)["road"])
    assert road(bare) is None, "and the bare game kept none"
    assert state(kept) == state(bare) == state(alone)
    assert digests(copied) == digests(kept)


def _three_ships() -> Any:
    """The frigate under sail, and two more of her country near her worked by the second as she is,
    each with a captain's seat: a second frigate of her class, and a merchant brig."""
    from test_crews import put, world_at

    w = world_at(49.5, -5.5)
    w.submit("set plain sail")
    bound = "bound for Falmouth"
    put(w, "frigate", "britain", "49 31 N 5 29 W", bound, bound, name="Consort")
    put(w, "merchant brig", "britain", "49 30.5 N 5 31 W", bound, bound, name="X")
    w.run(300)
    assert sorted(h.ship.name for h in w.hulls.values()) == ["Amazon", "Consort", "X"]
    return w


def test_a_model_aboard_another_ship_is_served_no_road_of_hers():
    """All that is handed to the painter for a picture asked at each captain's station: aboard each
    ship her own road alone (old: aboard the brig none, whose file gives no walls); and with no ship
    in sight is any road served."""
    from test_painter import Canvas

    from freesail.agents.pictures import SHIP, Seat
    from freesail.ui.painter import ORBIT, Painter

    def roads(v: Any, at: str = "") -> dict[str, Any]:
        if isinstance(v, list | tuple):
            v = dict(enumerate(v))
        if not isinstance(v, dict):
            return {}
        out = {f"{at}/{k}": x for k, x in v.items() if k == "wake"}
        for k, x in v.items():
            out |= roads(x, f"{at}/{k}")
        return out

    w, found = _three_ships(), {}
    for hull in w.hulls.values():
        canvas = Canvas(5, 4)
        seat = Seat(hull, hull.id, "captain")
        for aim in ({}, {"deck": True}):
            Painter(canvas, gl=True, orbit=ORBIT).paint_for(w, seat, SHIP, "", "now", "", aim)
        assert len(canvas.asked) == 2 and all(r["snapshot"]["ships"] for r in canvas.asked)
        found[hull.ship.name] = [roads(r) for r in canvas.asked]
    (hers, _), (consorts, _), (brigs, _) = found["Amazon"], found["Consort"], found["X"]
    assert set(hers) == set(consorts) == set(brigs) == {"/snapshot/wake"}
    roads_ = [v["/snapshot/wake"]["road"] for v in (hers, consorts, brigs)]
    assert roads_[0] != roads_[1] != roads_[2] != roads_[0]


@pytest.mark.parametrize("order", ["wear ship", "tack"])
def test_where_it_is_not_known_a_straight_line_is_sure_enough(order):
    """`SURE_M` astern of her middle, through a wear and a tack, as long as she has way enough to
    leave anything to see: a straight line by the way she has is within half her breadth of the way
    she came (measured: 3.6 m in the wear, 5.9 m in the tack)."""
    import re

    from freesail.api import queries

    sure = int(re.search(r"SURE_M = (\d+)", (CLIENT / "water.js").read_text("utf-8"))[1])
    w, worst = _wearing(order=order), 0.0
    for _ in range(100):
        w.run(2)
        snap = queries.snapshot(w)
        north, east = snap["seaway"]["way"]
        v = math.hypot(north, east)
        if v < 1.2:  # the foam's own least (`foamy`, client/shipgl.js)
            continue
        _, n, e, _ = min(snap["wake"]["road"], key=lambda p: abs(math.hypot(p[1], p[2]) - sure))
        worst = max(worst, abs(n * east - e * north) / v)
    assert 1.0 < worst < w.ship.hull.spec.beam_m / 2 + 0.2, worst


# the snapshot of a ship who came straight on by `way` for the whole of her road
CAME = """
  const came = (way, tick, heading) => {
    const v = Math.hypot(way[0], way[1]), road = [];
    for (let s = 5; s <= 350; s += 5) road.push([s / v, -way[0] / v * s, -way[1] / v * s, v]);
    return {tick, ship: {heading: heading || 0}, seaway: {way},
      wake: {run: 100, at: [3, 4], road}}; };
  const at = (snap, t, ahead) => { const way = W.wayOf(snap);
    return W.road(W.roadOf(snap, t, way), snap.ship.heading, way, ahead || 0); };
"""


@needs_node
def test_her_road_is_what_is_served_in_her_own_axes_and_straight_on_where_none_is(tmp_path):
    got = _road(
        tmp_path,
        CAME
        + """
  const turned = {tick: 9, ship: {heading: 90 * rad}, seaway: {way: [0, 4]},
    wake: {run: 0, at: [0, 0], road: [[5, 0, -20, 4], [10, -10, -36, 4], [20, -40, -46, 3]]}};
  const none = {tick: 9, ship: {heading: 0}, seaway: {way: [4, 0]}};
  const few = Object.assign({}, none, {wake: {run: 0, at: [0, 0], road: [[3, -9, 8, 4]]}});
  const still = Object.assign({}, none, {seaway: {way: [0, 0]}});
  return {straight: at(came([4, 0], 50), 50, 20), turned: at(turned, 9), none: at(none, 9),
    few: at(few, 9), still: at(still, 9), sure: W.constants.SURE_M};
""",
    )
    xs = [p[0] for p in got["straight"]]
    assert xs[0] == pytest.approx(20) and xs == sorted(xs, reverse=True) and xs[-1] == -350
    assert all(abs(p[1]) < 1e-6 for p in got["straight"])
    # heading east, she came from the south: to starboard of her, astern
    assert [p[:2] for p in got["turned"][2:]] == [
        pytest.approx(q) for q in ([-20, 0], [-36, 10], [-46, 40])
    ]
    assert [p[4] for p in got["turned"][2:]] == [5, 10, 20] and got["turned"][-1][3] == 3
    sure = got["sure"]
    assert got["none"][-1][:3] == pytest.approx([-sure, 0, sure]), "and no farther"
    assert got["few"][2][:2] == pytest.approx([-9, 8])
    far = got["few"][-1]
    assert far[2] == pytest.approx(sure) and far[1] / far[0] == pytest.approx(-8 / 9), (
        "on by its leg"
    )
    assert len(got["still"]) == 2, "her middle and no road"


@needs_node
def test_her_road_lies_to_windward_as_she_makes_leeway(tmp_path):
    """Set five degrees to starboard of where she points, she leaves it on her larboard quarter."""
    got = _road(
        tmp_path,
        CAME
        + """
  const by = {ship: {heading: 0.7, speed_through_water: 3.6, leeway: 5 * rad}}, way = W.wayOf(by);
  return {v: Math.hypot(way[0], way[1]), road: at(came(way, 7, 0.7), 7),
    served: W.wayOf(Object.assign({seaway: {way: [1, 2]}}, by)), none: W.wayOf({ship: {}})};
""",
    )
    assert got["v"] == pytest.approx(3.6), "her speed is served in metres a second"
    x, y = got["road"][-1][:2]
    assert x < -300 and math.degrees(math.atan2(y, x)) % 360 == pytest.approx(185, abs=0.1)
    assert got["served"] == [1, 2] and got["none"] == [0, 0]


@needs_node
def test_between_two_snapshots_she_goes_on_and_the_water_lies_still(tmp_path):
    """The page's clock runs a little behind the last snapshot and on past it: her road is drawn
    from where she is then, each piece of it keeping its place in the water, its age by the clock
    and its own figure of the metres run, which the foam's patterns go by. Lying still, it only
    ages."""
    got = _road(
        tmp_path,
        CAME
        + """
  const snap = came([3, 0], 50), by = (t) => { const c = W.roadOf(snap, t, [3, 0]);
    return {at: c.at, run: c.run, road: W.road(c, 0, [3, 0], 0).slice(2).map(p =>
      [c.at[0] + p[0], p[4] - t, p[5]])}; };
  const laid = came([3, 0], 50); laid.seaway.way = [0, 0];
  const rest = (t) => at(laid, t).slice(2).map(p => [p[0], p[4]]);
  return {behind: by(48.5), now: by(50), on: by(52), rest: rest(50), later: rest(90)};
""",
    )
    now, behind, on = got["now"], got["behind"], got["on"]
    assert now["at"] == [3, 4] and now["run"] == 100
    assert behind["at"] == pytest.approx([-1.5, 4]) and behind["run"] == pytest.approx(95.5)
    assert on["at"] == pytest.approx([9, 4]) and on["run"] == pytest.approx(106)
    # past the tick her middle then is a point of the road too, and behind it none newer is
    for other in (behind["road"], on["road"][1:]):
        same = now["road"][-len(other) :]
        assert np.allclose(np.array(other)[:, :2], np.array(same)[:, :2])
        # (told from the last whole turn of the patterns)
        turns = (np.array(other)[:, 2] - np.array(same)[:, 2]) / 512
        assert np.allclose(turns, np.round(turns))
    assert len(on["road"]) == len(now["road"]) + 1
    assert [p[0] for p in got["rest"]] == [p[0] for p in got["later"]]
    assert all(
        b[1] == pytest.approx(a[1] + 40) for a, b in zip(got["rest"], got["later"], strict=True)
    )


@needs_node
def test_nothing_of_her_place_is_asked_for_or_told(tmp_path):
    """What the view is given of the water, for a snapshot with a place and for one with none: the
    same to the last figure, and no more than what is listed here."""
    data = _sails_set(FRIGATE, True)
    got = _road(
        tmp_path,
        CAME
        + """
  const ship = {heading: 1, heel: 0.1, speed_through_water: 3, leeway: 0.05};
  const one = (extra) => W.about(d.graph, Object.assign(came([2, 1], 10),
    {ship: Object.assign({}, ship, extra)}), 10, null);
  return [one({}), one({lat_deg: 36.1, lon_deg: -5.4, position: [36.1, -5.4], x: 900, y: 70})];
""",
        graph=data["graph"],
    )
    assert got[0] == got[1]
    known = "key road end line breadths heading at v bow share most wave wind lean wet"
    assert set(got[0]) == set(known.split())
    assert got[0]["at"] == [3, 4], "metres from where the game began to keep her road"


@needs_node
def test_the_water_meets_her_farther_out_on_the_lee_bow(tmp_path):
    data = _sails_set(FRIGATE, True)
    got = _road(
        tmp_path,
        """
  const line = W.lineOf(d.graph.hull), n = line.breadths.length, v = 4.2;
  const at = (heel, lean) => W.breadthsAt(d.graph.hull, line, heel, W.bowWave(v), W.waveM(v), lean);
  return {line, n, upright: at(0, 0), heeled: at(6 * rad, 0.3), waves: [2, 4, 8].map(W.waveM),
    bow: [0, 0.2, 2, 4, 40].map(W.bowWave)};
""",
        graph=data["graph"],
    )
    line, n = got["line"], got["n"]
    assert -23 < line["aft"] < -20 and 20 < line["fore"] < 24 and 5.5 < line["half"] < 6.1
    for i in range(n):
        assert got["upright"][i] == pytest.approx(got["upright"][n + i])
    bow = range(n - 6, n - 1)
    lee = sum(got["heeled"][i] for i in bow)
    weather = sum(got["heeled"][n + i] for i in bow)
    assert lee > weather + 1.0
    # the deep water's own law, the seaway's: four times as long for twice the way
    assert got["waves"][1] == pytest.approx(2 * math.pi * 16 / 9.81)
    assert got["waves"][2] == pytest.approx(4 * got["waves"][1])
    assert got["bow"][:2] == [0, 0] and got["bow"][2] < got["bow"][3] < got["bow"][4] <= 1.8


SEA = """(a) => {
  const P = Projection, G = ShipGL, cv = document.getElementById('gl') || document.body
    .appendChild(Object.assign(document.createElement('canvas'),
      {id: 'gl', width: 640, height: 400}));
  cv.style.width = '640px'; cv.style.height = '400px';
  const s = Inside.opened(a.graph, P.buildSkeleton(a.graph, a.snap)), mesh = G.meshOf(s, {});
  const v = a.look.map((q, i) => q - a.eye[i]);
  const deck = {at: a.eye, turn: Math.atan2(v[1], v[0]),
    rise: Math.atan2(v[2], Math.hypot(v[0], v[1])), glass: 0};
  // straight on for the whole of her road, or as `a.wake` has it
  const came = (v) => [...Array(v > 0 ? 70 : 0).keys()].map(i => 5 * (i + 1))
    .map(s => [s / v, -s, 0, v]);
  const shot = (v) => {
    const snap = {tick: 50, ship: {heading: 0, heel: 0, speed_through_water: v, leeway: 0},
      wake: a.wake === undefined ? {run: 0, at: [0, 0], road: came(v)} : a.wake};
    const water = v === null ? null : Water.about(a.graph, snap, 50, null);
    const r = G.render(cv, s, 0, 0, {mesh, deck, water, light: a.sun, shadow: false, wind: 4,
      haze: 30000, finish: true, preserve: true});
    return r ? cv.toDataURL() : String(G.failed(cv));
  };
  return (a.ways || [null, 0, 4.1]).map(shot);  // none of it, lying still, and at eight knots
}"""


@pytest.fixture(scope="module")
def water_page():
    from test_ship_gl import chromium

    for browser in chromium():
        pg = browser.new_page()
        pg.set_content("<html><body></body></html>")
        pg.add_style_tag(path=str(CLIENT / "style.css"))
        for name in VIEW_SCRIPTS:
            pg.add_script_tag(path=str(CLIENT / name))
        yield pg


def _seen(page, eye: list[float], look: list[float], ways=None, **wake) -> list[np.ndarray]:
    from test_ship_gl import DAY_SUN, decode

    data = _guns(_sails_set(FRIGATE, False), "secured")
    got = page.evaluate(
        SEA, {**data, "sun": DAY_SUN, "eye": eye, "look": look, "ways": ways, **wake}
    )
    return [decode(u)[..., :3] for u in got]


def test_no_way_on_raises_nothing_and_way_on_leaves_a_road_astern(water_page):
    """The sea astern of her, seen from over her taffrail: lying still, what it was with none of
    this, to the last pixel; at eight knots, streaks of white on the road, not white all over (the
    owner's V-g84, "Soften the wake"), and nothing beside it."""
    none, still, going = _seen(water_page, [-30.0, 0.0, 12.0], [-70.0, 0.0, 0.0])
    assert np.array_equal(none, still)
    brighter = going.mean(axis=2) - none.mean(axis=2)
    road, beside = brighter[200:400, 260:380], brighter[200:400, :60]
    streaks = (road > 20).mean()
    assert 0.03 < streaks < 0.4 and np.percentile(road, 99) > 35, streaks
    assert abs(beside.mean()) < 4


def test_her_foam_goes_by_her_speed(water_page):
    """Next to nothing at three knots, clear at eight, strong at eleven (V-g84): what is white of
    the sea off her larboard side and astern, seen from over her quarter."""
    eye, look = [-45.0, -40.0, 34.0], [-12.0, -6.0, 0.0]
    knots = [None, 3 * 0.5144, 8 * 0.5144, 11 * 0.5144]
    none, *going = (p.mean(axis=2) for p in _seen(water_page, eye, look, knots))
    white = [int((p - none > 25).sum()) for p in going]
    assert white[0] < 60 and white[1] > 1200 and white[2] > 1.5 * white[1], white


def test_no_hair_line_is_drawn_where_her_wave_passes_through_the_seas_level(water_page):
    """Looked at along the water off her larboard quarter, at eleven knots and clear of her foam:
    the sea's shade goes smoothly from pixel to pixel (measured 2.0 at the most). Her wave's slopes,
    once left out where its height is nought, drew its contour there as a line of bare sea (7.0)."""
    eye, look = [-18.0, -50.0, 6.0], [-20.0, -26.0, 0.0]
    none, going = (p.mean(axis=2) for p in _seen(water_page, eye, look, [None, 11 * 0.5144]))
    hers = (going - none)[210:390, 20:620]
    bend = np.abs(hers[:, 4:] - 2 * hers[:, 2:-2] + hers[:, :-4])
    assert np.abs(hers).max() > 3.0, "her waves are there"
    assert bend.max() < 4.0, bend.max()


def test_the_foam_lies_along_the_way_she_came_and_goes_no_farther_than_it_is_known(water_page):
    """From high over her, her head to the right: come straight on, her road is white straight
    astern; come round from starboard, it is white along that, and the water astern is bare. With
    nothing known of the way she came it is bare astern of her altogether. One page draws all
    three at one tick: its maps of the water are kept by the road too, not by the clock alone."""
    eye, look, v = [-60.0, 0.1, 150.0], [-60.0, 0.0, 0.0], 8 * 0.5144
    bend = [(s, 60 * math.sin(s / 60), 60 * (1 - math.cos(s / 60))) for s in range(5, 95, 5)]
    bent = {"run": 0, "at": [0, 0], "road": [[s / v, -ahead, out, v] for s, ahead, out in bend]}
    white = []
    for wake in ({}, {"wake": bent}, {"wake": None}):
        none, going = (p.mean(axis=2) for p in _seen(water_page, eye, look, [None, v], **wake))
        foam = (going - none > 12)[:, :420]  # her counter is at 440
        white.append([int(foam[260:305, :340].sum()), int(foam[305:].sum()), int(foam.sum())])
    straight, round_, unknown = white
    assert straight[0] > 400 and straight[1] == 0, white
    assert round_[0] == 0 and round_[1] > 400, white
    assert unknown[2] < 10, white


MAP = """(a) => {
  const P = Projection, G = ShipGL, cv = Object.assign(document.createElement('canvas'),
    {width: 64, height: 40});
  document.body.appendChild(cv);
  const s = Inside.opened(a.graph, P.buildSkeleton(a.graph, a.snap)), mesh = G.meshOf(s, {});
  const v = a.v, came = [...Array(68).keys()].map(i => 5 * i).map(d => [d / v, -d, 0, v]);
  const packed = (f) => { const b = new Uint8Array(f.buffer); let s = '';
    for (let i = 0; i < b.length; i += 32768) s += String.fromCharCode(...b.subarray(i, i + 32768));
    return btoa(s); };
  return a.shots.map(([t, wind]) => {
    const snap = {tick: t, wind: {mean_speed: wind}, ship: {heading: 0, heel: 0,
      speed_through_water: v, leeway: 0}, wake: {run: (v * t) % 512, at: [(v * t) % 64, 0],
      road: came}};
    G.render(cv, s, 0, 0, {mesh, deck: {at: [-30, 0, 12], turn: Math.PI, rise: 0, glass: 0},
      water: Water.about(a.graph, snap, t, null), light: a.sun, shadow: false, wind: 4,
      haze: 30000});
    const m = G.waterMap(cv), line = Water.lineOf(a.graph.hull);
    return {w: m.width, h: m.height, box: m.box, data: packed(m.data), aft: line.aft,
      half: line.half}; });
}"""


def test_the_waves_that_follow_her_stand_and_the_water_goes_through_them(water_page):
    """The owner (V-g94): "totally static ... surely they should be rippling or moving somehow?"
    Steady at ten knots: along the middle of her road the crests that follow her stay where they
    are to her, a wave's length apart, and how high each is at a place fixed to her changes from
    second to second, as the water goes aft through it. Five or six are told, and then no more; the
    wind's sea goes over them, in a gale nearly all. Her bow's and her stern's arms, the foam and
    the slick have nothing of this in them: they are the same to the last figure."""
    from test_ship_gl import DAY_SUN

    v = 10 * 0.5144
    shots = [[50, 5.0], [51, 5.0], [53, 5.0], [56, 5.0], [50, 0.0], [50, 15.0], [50, 1e6]]
    data = _guns(_sails_set(FRIGATE, False), "secured")
    got = water_page.evaluate(MAP, {**data, "sun": DAY_SUN, "v": v, "shots": shots})
    maps = [
        np.frombuffer(base64.b64decode(m["data"]), np.float32).reshape(m["h"], m["w"], 4)
        for m in got
    ]
    x = got[0]["box"][0] + (np.arange(got[0]["w"]) + 0.5) / got[0]["w"] / got[0]["box"][2]
    y = got[0]["box"][1] + (np.arange(got[0]["h"]) + 0.5) / got[0]["h"] / got[0]["box"][3]
    k0, astern = 9.81 / v**2, got[0]["aft"] - x  # metres abaft her counter
    lam = 2 * math.pi / k0
    none = maps[6][..., 0]  # with a wind that leaves none of them
    square = [m[..., 0] - none for m in maps]
    middle = np.abs(y).argmin()

    def told(h: np.ndarray, n: int) -> tuple[float, float]:
        """The `n`th wave astern along the middle: how high, and how far off its place."""
        here = np.abs(astern - n * lam) < lam / 2
        c, s = (float(np.mean(h[middle, here] * f(k0 * astern[here]))) for f in (np.cos, np.sin))
        return 2 * math.hypot(c, s), math.atan2(s, c) / k0

    for n in (2, 3, 4):
        highs, off = zip(*(told(h, n) for h in square[:4]), strict=True)
        assert max(highs) > 0.02 and max(highs) - min(highs) > 0.25 * max(highs), (n, highs)
        crests = [o for o, high in zip(off, highs, strict=True) if high > 0.3 * max(highs)]
        assert max(map(abs, crests)) < 0.12 * lam, (n, off)
    first, far = told(square[0], 2)[0], np.abs(square[0][:, astern > 7.5 * lam]).max()
    assert far < 0.02 * max(first, 0.02), "no ladder to the horizon"
    most = [float(h.std()) for h in (square[4], square[0], square[5])]
    assert most[0] > 1.3 * most[1] > 1.3 * 2.0 * most[2] > 0, (most, "calm, a breeze, a gale")
    # and nothing else is touched
    for m in maps[4:]:
        assert np.array_equal(m[..., 1:3], maps[0][..., 1:3]), "the foam and the slick"
    beyond = np.abs(y)[:, None] > got[0]["half"] + 0.36 * np.maximum(astern, 0)[None, :] + 0.3
    assert np.abs(square[4][beyond]).max() < 1e-6 and np.abs(none[beyond]).max() > 0.05, "the arms"


def test_her_bow_wave_and_her_wet_side(water_page):
    """Her larboard bow from off it: white water where there was none, and the lowest of her side
    darker where it is wet, her side over that as it was."""
    none, still, going = _seen(water_page, [20.0, -16.0, 3.0], [13.0, -4.0, 1.4])
    assert (going.mean(axis=2) - still.mean(axis=2)).max() > 60
    top, rows = none[:130], slice(130, 400)
    assert np.array_equal(top, still[:130]) and np.array_equal(top, going[:130])
    was, wet = none.mean(axis=2)[rows], still.mean(axis=2)[rows]
    dark = was > 8  # her lowest strake is near black: by the share of it that is left
    share = wet[dark] / was[dark]
    # most of what is changed is darker; where it is seen at a glance it gives the sky back
    darker, lighter = (share < 0.98).sum(), (share > 1.02).sum()
    assert 0.5 < share.min() < 0.8 and (share < 0.85).sum() > 200 and darker > 3 * lighter


HEAVED = """(a) => {
  const P = Projection, G = ShipGL, cv = Object.assign(document.createElement('canvas'),
    {width: 320, height: 200});
  cv.style.width = '320px'; cv.style.height = '200px'; document.body.appendChild(cv);
  const s = Inside.opened(a.graph, P.buildSkeleton(a.graph, a.snap)), mesh = G.meshOf(s, {});
  const came = [...Array(70).keys()].map(i => 5 * (i + 1)).map(d => [d / 4.9, -d, 0, 4.9]);
  const snap = {tick: 50, ship: {heading: 0, heel: 0.03, speed_through_water: 4.9, leeway: 0.05},
    wake: {run: 0, at: [0, 0], road: came}};
  const water = Water.about(a.graph, snap, 50, null);
  return a.views.flatMap(v => [null, water].map(w => { const r = G.render(cv, s, 0, 0.03, {mesh,
      deck: {at: v.at, turn: v.turn, rise: v.rise, glass: 0}, water: w, heave: a.heave,
      light: a.sun, shadow: false, wind: 8, haze: 30000, finish: true, preserve: true});
    return r ? cv.toDataURL() : String(G.failed(cv)); }));
}"""


def test_the_sea_wets_her_outside_and_no_deck_of_hers(water_page):
    """In a seaway, as she goes down in it: by her wet side's own height her gun deck was wet within
    her, and the carriages on it, from the middle line to her lee side, with a straight edge along
    the planks. With the water about her or with none, what is seen within her is the same; and her
    side from without is the darker for it."""
    from test_ship_gl import DAY_SUN, decode

    within = [
        {"at": [2.0, 1.5, 3.2], "turn": 0.05, "rise": -0.5},
        {"at": [2.0, -1.5, 3.2], "turn": 3.1, "rise": -0.5},
    ]
    without = {"at": [4.0, 16.0, 2.0], "turn": -math.pi / 2, "rise": -0.12}
    data = _guns(_sails_set(FRIGATE, False), "secured")
    shot = {**data, "sun": DAY_SUN, "heave": -1.1, "views": [*within, without]}
    got = [decode(u)[..., :3] for u in water_page.evaluate(HEAVED, shot)]
    for dry, wet in zip(got[:4:2], got[1:4:2], strict=True):
        # the sea itself is seen over her rail: her own deck and guns are the lower half
        assert np.abs(dry[100:] - wet[100:]).max() < 2
    dry, wet = (p[:90].mean(axis=2) for p in got[4:])
    assert ((dry > 8) & (wet < 0.85 * dry)).mean() > 0.02


@needs_node
@pytest.mark.parametrize("path", [p.name for p in _files()])
def test_every_ships_waterline_can_be_had_and_only_the_frigate_is_given_the_water(tmp_path, path):
    data = _sails_set(path, False)
    got = _road(
        tmp_path,
        """
  const P = require(d.water.replace('water.js', 'projection.js'));
  const I = require(d.water.replace('water.js', 'inside.js'));
  return {line: W.lineOf(d.graph.hull),
    opened: !!I.opened(d.graph, P.buildSkeleton(d.graph, d.snap)).opened};
""",
        graph=data["graph"],
        snap=data["snap"],
    )
    # by her own size, an 11-foot yawl's as a three-decker's: over the 48 files it is 0.89 to 0.98
    # of her length along the rail, and its breadth 0.82 to 1.02 of her filed breadth
    line, hull = got["line"], data["graph"]["hull"]
    rail = hull["profile"]["rail_m"]
    assert 0.85 < (line["fore"] - line["aft"]) / (rail[-1][0] - rail[0][0]) < 1.0
    assert 0.78 < 2 * line["half"] / hull["beam_m"] < 1.05
    assert got["opened"] == bool(hull.get("bulkheads_m"))


def test_her_speed_as_the_game_serves_it_is_the_length_of_her_served_way():
    """The two roads `wayOf` has to her way through the water are one: a game's own snapshot, the
    frigate under sail (the speed once taken for knots, which halved it)."""
    from test_seaway import _pose

    from freesail.api import queries

    w = _pose()
    w.run(120)
    snap = queries.snapshot(w)
    north, east = snap["seaway"]["way"]
    ship = snap["ship"]
    assert ship["speed_through_water"] > 1.0
    assert math.hypot(north, east) == pytest.approx(ship["speed_through_water"], abs=0.01)
    to = ship["heading"] + ship["leeway"]
    assert math.cos(to - math.atan2(east, north)) == pytest.approx(1, abs=1e-4)
