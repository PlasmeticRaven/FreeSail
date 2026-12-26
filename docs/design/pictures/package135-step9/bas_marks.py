"""The marks of the channel of Bas in the ship's view, from a brig at two miles, at a mile and close
to (Report-Package135.md, step 9; the lead's nudges 385 and 394). Each picture is the page's own,
with a rule under it that says where the chart puts each mark, by bearing from the eye. Run from the
tree's folder:

    PYTHONPATH=.:tests python bas_marks.py OUT
"""

import math
import sys
import tempfile
import threading
import time
from datetime import datetime
from pathlib import Path

import uvicorn
from playwright.sync_api import sync_playwright
from test_page_keys import _chromium_path, _free_port

import freesail
from freesail import units
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.ui.server import Driver, create_app
from freesail.world.geo import bearing_and_distance, destination

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
MARKS = {
    "grand-chateau-aux-anglois": "English Castle",
    "ile-verte-roscoff": "Isle Verte",
    "roche-piguet": "Roche Piguet",
    "pierre-blanche-bas": "Pierre Blanche",
}
CW = "channel-west"
LENS = math.radians(40.0)  # client/shipgl.js, ORBIT_FOV


def world_at(place, heading, day, hour, minute):
    w = make_world(
        7,
        "data/ships/brig.yaml",
        Scenario(
            start_time=datetime(1805, 6, day, hour, minute),
            wind_from_deg=270.0,
            wind_speed_kn=12.0,
            gustiness=0.0,
            variability=0.0,
            ship_heading_deg=heading,
            ship_speed_kn=3.0,
            position={"lat_deg": place.lat_deg, "lon_deg": place.lon_deg},
            chart=CW,
            ports=["roscoff"],
            nation="britain",
        ),
    )
    w.submit("set the topsails")
    w.submit(f"steer {heading:03.0f}")
    w.run(5)
    return w


def shoot(pw, name, world, turn):
    d = Driver(world)
    t = Path(tempfile.mkdtemp())
    app = create_app(d, consent_records=t / "c", saves_dir=t / "saves")
    port = _free_port()
    s = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
    threading.Thread(target=s.run, daemon=True).start()
    while not s.started:
        time.sleep(0.05)
    b = pw.chromium.launch(executable_path=_chromium_path())
    pg = b.new_page(viewport={"width": 1500, "height": 1000})
    pg.goto(f"http://127.0.0.1:{port}/?view=webgl")
    pg.wait_for_function("window.FreeSailApp && FreeSailApp.state.snapshot", timeout=90000)
    # the eye astern of her and a little to one side; the wheel a step farther than at home
    pg.evaluate("(f) => { FreeSailApp.state.facingOverride = f; }", math.radians(180.0 + turn))
    pg.wait_for_timeout(5000)
    box = pg.query_selector("#ship-view").bounding_box()
    pg.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    pg.mouse.wheel(0, 200)
    pg.wait_for_timeout(5000)
    file = OUT / f"{name}.png"
    pg.screenshot(path=str(file), clip=box)
    b.close()
    s.should_exit = True
    d.stop()
    heading = units.rad_to_deg(world.ship.heading)
    look = (heading + turn) % 360.0
    here = world.position
    rows = []
    for k, words in MARKS.items():
        f = world.chart.features[k]
        brg, m = bearing_and_distance(here, f.position)
        off = (brg - look + 180.0) % 360.0 - 180.0
        lens = 0.5 * box["height"] / math.tan(LENS / 2)
        x = 0.5 * box["width"] + lens * math.tan(math.radians(off))
        rows.append((words, brg, m, x))
    tide = world.tide_height_m
    print(name, freesail.__file__, here, f"heading {heading:.1f} look {look:.1f} tide {tide:.1f}")
    for r in rows:
        print(f"   {r[0]:15s} bears {r[1]:5.1f}, {r[2]:5.0f} m, at x {r[3]:.0f}")
    return file, rows, tide, box


def ruled(file, rows, words):
    """The picture with a rule under it: a line up to where the chart has each mark, and its words
    to the left of the line, each mark on a row of its own."""
    from PIL import Image, ImageDraw, ImageFont

    img = Image.open(file).convert("RGB")
    w, h = img.size
    out = Image.new("RGB", (w, h + 150), "white")
    out.paste(img, (0, 0))
    draw = ImageDraw.Draw(out)
    font = ImageFont.load_default(16)
    shown = [r for r in sorted(rows, key=lambda r: r[3]) if 0 <= r[3] <= w]
    for i, (mark, brg, m, x) in enumerate(shown):
        text = f"{mark}, {brg:03.0f}, {m:,.0f} m"
        y = h + 8 + 22 * i
        draw.line([(x, h - 14), (x, y + 10)], fill="black", width=1)
        at = x - 6 - draw.textlength(text, font=font)
        draw.text((at, y), text, fill="black", font=font)
    for k, line in enumerate(words):
        draw.text((8, h + 100 + 24 * k), line, fill="black", font=font)
    out.save(file)


def main():
    from freesail.world.chart import load_chart

    chart = load_chart(CW)
    castle = chart.features["grand-chateau-aux-anglois"].position
    # with the Castle on 088 at two miles the Isle Verte stands before the Pierre Blanche
    two = destination(castle, 256.0, 2.0 * 1852.0)
    one, close = (destination(castle, 268.0, 1852.0 * m) for m in (1.0, 0.3))
    morning, afternoon = (21, 10, 25), (21, 16, 0)  # June 1805: near a neap's high water, its ebb
    shots = (
        ("two-miles", two, 80.0, 19.0, morning, "two miles off the English Castle, it on 076"),
        ("a-mile", one, 88.0, 13.0, morning, "a mile off the English Castle, it on 088"),
        ("close-to", close, 110.0, 0.0, morning, "three cables off the English Castle"),
        ("close-to-low", close, 110.0, 0.0, afternoon, "there, five and a half hours later"),
    )
    with sync_playwright() as pw:
        for name, at, heading, turn, when, words in shots:
            w = world_at(at, heading, *when)
            file, rows, tide, box = shoot(pw, name, w, turn)
            ruled(
                file,
                rows,
                (
                    f"A brig {words}; the tide {tide:.1f} m above the chart's datum.",
                    "Under it, where the chart puts each mark: its bearing and distance from her.",
                ),
            )


main()
