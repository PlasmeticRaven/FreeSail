"""The xebec in the finished view (Report-Package135.md, section 22; the lead's nudge 405): as our
own ship close-hauled and well eased, and as another ship in sight from a brig. Each picture is the
page's own, and every message of its console, failed ask and refusal is printed. Run from the folder
of a tree that has her files:

    PYTHONPATH=.:tests python xebec_looks.py OUT
"""

import io
import math
import sys
import tempfile
import threading
import time
from datetime import datetime
from pathlib import Path

import uvicorn
from PIL import Image
from playwright.sync_api import sync_playwright
from test_page_keys import _chromium_path, _free_port

from freesail import units
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.ui.server import Driver, create_app
from freesail.world.crews import promote
from freesail.world.geo import bearing_and_distance, destination
from tests.test_brains import put

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
WIND_FROM, WIND_KN = 270.0, 14.0
# our own ship: the file, how far off the wind she steers, and the view's facing
OWN = {
    "s9-15-xebec-close-hauled": ("xebec", 60.0, 120.0, None),
    "s9-15-xebec-well-eased": ("xebec", 135.0, 60.0, None),
    # her quarter close to, cut from the page's picture as (left, top, right, bottom)
    "s9-15-xebec-mizzen-yard-at-the-rail": ("xebec", 135.0, 120.0, (420, 430, 760, 630)),
}


def world_of(file: str, off: float):
    """The ship of `file` twenty minutes under way `off` degrees from the wind, sails trimmed."""
    head = (WIND_FROM - off) % 360
    where = {"lat_deg": 49.5, "lon_deg": -5.5}
    day = Scenario(
        start_time=datetime(1805, 6, 12, 10, 0),
        wind_from_deg=WIND_FROM,
        wind_speed_kn=WIND_KN,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=head,
        ship_speed_kn=4.0,
        position=where,
        region="channel-west",
        ports=["falmouth", "plymouth", "brest"],
        nation="britain",
    )
    world = make_world(7, f"data/ships/{file}.yaml", day)
    for order in ("set plain sail", f"steer {head:03.0f}", "trim sails"):
        world.submit(order)
    world.run(900)
    world.submit("trim sails")
    world.run(300)
    return world


def shoot(play, name: str, world, facing: float, cut: tuple | None) -> None:
    """The page's own WebGL picture of `world` from `facing`, and what its console said."""
    driver, away = Driver(world), Path(tempfile.mkdtemp())
    app = create_app(driver, consent_records=away / "c", saves_dir=away / "saves")
    port = _free_port()
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
    threading.Thread(target=server.run, daemon=True).start()
    while not server.started:
        time.sleep(0.05)
    browser = play.chromium.launch(executable_path=_chromium_path())
    page = browser.new_page(viewport={"width": 2200, "height": 1400})
    said: list[str] = []
    page.on("console", lambda m: said.append(f"{m.type}: {m.text}"))
    page.on("pageerror", lambda e: said.append(f"page error: {e}"))
    page.on("requestfailed", lambda r: said.append(f"failed: {r.url}"))
    page.on("response", lambda r: said.append(f"{r.status}: {r.url}") if r.status >= 400 else None)
    page.goto(f"http://127.0.0.1:{port}/?view=webgl")
    page.wait_for_function("window.FreeSailApp && FreeSailApp.state.snapshot", timeout=90000)
    page.wait_for_function("!document.getElementById('ship-gl').hidden", timeout=60000)
    ships = page.evaluate("(FreeSailApp.state.snapshot.ships || []).length")
    page.wait_for_function(
        "(n) => !n || FreeSailApp.shipsDrawn().length === n", arg=ships, timeout=60000
    )
    page.evaluate(
        "(f) => { FreeSailApp.state.facingOverride = f; FreeSailApp.drawShip(); }",
        math.radians(facing),
    )
    page.wait_for_timeout(2500)
    box = page.query_selector("#ship-view").bounding_box()
    picture = Image.open(io.BytesIO(page.screenshot(clip=box))).convert("RGB")
    if cut:
        picture = picture.crop(cut)
        picture = picture.resize((picture.width * 3, picture.height * 3), Image.LANCZOS)
    picture.save(OUT / f"{name}.webp", quality=88)
    sheets = {k: round(math.degrees(s.sheet_angle)) for k, s in world.ship.sails.items()}
    sheets = {k: a for k, a in sheets.items() if k.endswith(".lateen")}
    print(name, picture.size, "sheets", sheets, "ships in sight", ships, "said", sorted(set(said)))
    browser.close()
    server.should_exit = True
    driver.stop()


def another() -> tuple:
    """A brig with the wind before her beam, and the xebec of Spain on her quarter; the facing that
    has her clear of the brig's sails."""
    world = world_of("brig", 75.0)
    head = units.rad_to_deg(world.ship.heading)
    at = destination(world.position, (head + 290.0) % 360, 0.55 * units.CABLE)
    where = {"lat_deg": at.lat_deg, "lon_deg": at.lon_deg}
    her = put(world, "xebec", "spain", where, "", intent="bound for Brest", name="Gamo")
    promote(world, her)
    world.run(75)
    bearing, _ = bearing_and_distance(world.position, her.position)
    off = (bearing - units.rad_to_deg(world.ship.heading)) % 360
    return world, (off + 180.0 - 17.0) % 360


with sync_playwright() as playing:
    for title, (ship, wind_off, facing_deg, part) in OWN.items():
        shoot(playing, title, world_of(ship, wind_off), facing_deg, part)
    shoot(playing, "s9-15-xebec-another-ship", *another(), None)
