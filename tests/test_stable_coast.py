"""Local playtest checks of the optional stable coast and distant stations."""

import math
from concurrent.futures import ThreadPoolExecutor

from freesail.api import viewer_coast as v
from freesail.world.chart import load_chart
from freesail.world.scenarios import load_scenario

BAS = (48.7356, -4.016)


def _read(n, e, tide, reach, grid):
    lat, lon = BAS
    kx = v.M_PER_DEG * math.cos(math.radians(lat))
    return v.coast_from(
        load_chart("channel-west"),
        lat + n / v.M_PER_DEG,
        lon + e / kx,
        tide,
        reach,
        31,
        anchor=BAS,
        grid=grid,
    )


def test_rolling_and_rebuilt_agree_even_as_the_tide_changes():
    grid = v.CoastGrid()
    for case in [
        (0, 0, 0, 24000),
        (5, -6, 0, 24000),
        (65, 36, 2, 24000),
        (-231, -457, 0, 5800),
        (231, 411, 1, 24000),
        (231, 411, 4, 24000),
    ]:
        assert _read(*case, grid) == _read(*case, None)
    assert len(grid._windows) == 3


def test_the_land_stays_put_and_the_view_moves():
    grid = v.CoastGrid()
    a = _read(0, 0, 0, 24000, grid)
    b = _read(5, -4, 0, 24000, grid)
    for old, new in zip(a["rings"][:2], b["rings"][:2], strict=True):
        assert old["heights_dm"] == new["heights_dm"]
        assert old["kinds"] == new["kinds"]
        assert abs(new["offset_m"][0] + 5) < 1e-6
        assert abs(new["offset_m"][1] - 4) < 1e-6
    assert len(a["rings"]) == len(b["rings"]) == 3
    assert v.grid_anchor(BAS, BAS[0] + 0.005, BAS[1]) == BAS
    assert v.grid_anchor(BAS, 50.1631, -5.0345) == (50.1631, -5.0345)


def test_two_readers_can_roll_the_same_grid_both_ways():
    grid = v.CoastGrid()
    _read(0, 0, 0, 5000, grid)
    cases = [(121, 61, 1, 5000), (-345, 233, 0, 4000)]
    with ThreadPoolExecutor(2) as pool:
        replies = [pool.submit(_read, *c, grid) for c in cases]
        for c, reply in zip(cases, replies, strict=True):
            assert reply.result() == _read(*c, None)


def test_maker_keeps_the_stationed_choice(tmp_path):
    from test_harbour import _save_in_the_maker, browser_page

    session = browser_page.__wrapped__(tmp_path)
    pg, live, port, errors = next(session)
    try:
        pg.goto(live.url + "/harbour")
        pg.wait_for_function(
            "window.freesailHarbour && window.freesailHarbour.ready", timeout=60000
        )
        pg.click("nav.tabs button[data-tab=maker]")
        pg.select_option("#m-pick", "data/scenarios/lugger-roscoff.yaml")
        pg.click("#btn-m-read")
        pg.wait_for_function(
            "document.getElementById('m-source').textContent.includes('lugger-roscoff')"
        )
        pg.click("#maker fieldset[data-part=sea] > legend")
        pg.select_option('[data-field="crewed.stationed"]', "always")
        pg.fill('[data-field="crewed.cap"]', "7")
        pg.fill("#m-name", "any-distance")
        _save_in_the_maker(pg)
        sf = load_scenario(port.place / "any-distance.yaml")
        assert sf.scenario.crewed["stationed"] == "always" and sf.scenario.crewed["cap"] == 7
        assert not errors
    finally:
        session.close()
