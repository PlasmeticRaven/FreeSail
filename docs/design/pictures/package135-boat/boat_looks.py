"""Her boat aboard, veered astern and hoisted in again, left to right, in each view, on one page
never loaded again (docs/design/Report-Package135.md, its first report; carried fault 253). Each
picture is the page's own, and every message of its console, failed ask and refusal is printed.
Run from the tree's folder:

    PYTHONPATH=.:tests python docs/design/pictures/package135-boat/boat_looks.py OUT [SHIP ...]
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
from freesail.world.boats import boat_place, boats_in_tow_now, errands_boat

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
SHIPS = sys.argv[2:] or ["brig"]
VIEWS = {"plain": "?view=svg", "webgl": "?view=webgl", "webgl-fixed": "?view=webgl&orbit=0"}
FACING = 120.0  # degrees from her bow


def world_of(file: str):
    """The ship of `file` close to the wind under easy sail in a fresh breeze off Falmouth."""
    day = Scenario(
        start_time=datetime(1805, 6, 12, 10, 0),
        wind_from_deg=270.0,
        wind_speed_kn=12.0,
        gustiness=0.0,
        variability=0.0,
        ship_heading_deg=195.0,
        ship_speed_kn=3.0,
        position={"lat_deg": 49.9, "lon_deg": -4.9},
        region="channel-west",
        ports=["falmouth", "plymouth", "brest"],
        nation="britain",
        sea=True,
    )
    world = make_world(7, f"data/ships/{file}.yaml", day)
    for order in ("set plain sail", "steer 195", "trim sails"):
        world.submit(order)
    world.run(900)
    return world


def place(world) -> str:
    return boat_place(world, errands_boat(world.ship), boats_in_tow_now(world))


def run(driver, seconds: int) -> None:
    """The game run on with nothing sent to the pages: a page slower than the game's snapshots
    draws each in turn and so falls behind (carried fault 256)."""
    with driver.lock:
        driver.world.run(seconds)


def until(driver, order: str, wanted: str) -> int:
    """`order` given and the game run on until her boat's place is `wanted`; the seconds taken."""
    said = driver.submit(order)
    print("   ", said.text)
    for n in range(0, 3600, 10):
        if place(driver.world) == wanted:
            return n
        run(driver, 10)
    print("\n".join(e.text for e in driver.world.log.tail(12)))
    raise AssertionError(f"{order}: her boat is {place(driver.world)}")


def picture(page):
    page.evaluate(
        "(f) => { FreeSailApp.state.facingOverride = f; FreeSailApp.drawShip(); }",
        math.radians(FACING),
    )
    page.wait_for_timeout(1500)
    box = page.query_selector("#ship-view").bounding_box()
    return Image.open(io.BytesIO(page.screenshot(clip=box))).convert("RGB")


def side_by_side(name: str, made: list) -> None:
    sheet = Image.new("RGB", (sum(p.width for p in made), max(p.height for p in made)), "white")
    x = 0
    for p in made:
        sheet.paste(p, (x, 0))
        x += p.width
    sheet.save(OUT / f"{name}.webp", quality=86)


def shoot(play, file: str) -> None:
    world = world_of(file)
    driver, away = Driver(world), Path(tempfile.mkdtemp())
    app = create_app(driver, consent_records=away / "c", saves_dir=away / "saves")
    port = _free_port()
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
    threading.Thread(target=server.run, daemon=True).start()
    while not server.started:
        time.sleep(0.05)
    driver.hold()
    browser = play.chromium.launch(executable_path=_chromium_path())
    said: list[str] = []
    pages, made = {}, {view: [] for view in VIEWS}
    for view, query in VIEWS.items():
        page = browser.new_page(viewport={"width": 1500, "height": 1000})
        page.on("console", lambda m: said.append(f"{m.type}: {m.text}"))
        page.on("pageerror", lambda e: said.append(f"page error: {e}"))
        page.on(
            "response", lambda r: said.append(f"{r.status}: {r.url}") if r.status >= 400 else None
        )
        page.goto(f"http://127.0.0.1:{port}/{query}")
        page.wait_for_function("window.FreeSailApp && FreeSailApp.state.snapshot", timeout=90000)
        page.wait_for_timeout(1500)
        pages[view] = page
    kn = units.ms_to_knots(world.ship.dyn.u)
    print(file, f"{kn:.1f} kn, wind 12 kn, her boat {errands_boat(world.ship).name}")
    steps = [
        ("aboard", None, "aboard"),
        ("in tow", "veer the boat astern", "in_tow"),
        ("hoisted in", "hoist in the boat", "aboard"),
    ]
    for step, order, wanted in steps:
        if order == "hoist in the boat":  # hauled alongside with little way on her alone
            driver.submit("all hands")
            driver.submit("heave to")
            run(driver, 420)
        elif order and units.ms_to_knots(world.ship.dyn.u) > 5.0:  # too fast to tow her
            driver.submit("heave to")
            run(driver, 420)
        took = until(driver, order, wanted) if order else 0
        driver.tick(5)
        for view, page in pages.items():
            page.wait_for_function(
                "(w) => FreeSailApp.state.snapshot.boats[0].place === w", arg=wanted, timeout=30000
            )
            made[view].append(picture(page))
        print("   ", step, f"{took} s", f"{units.ms_to_knots(world.ship.dyn.u):.1f} kn")
    for view, pictures in made.items():
        side_by_side(f"{file}-{view}", pictures)
    print("    said:", sorted({m.split("]")[-1] for m in said}))
    browser.close()
    server.should_exit = True
    driver.stop()


with sync_playwright() as playing:
    for ship in SHIPS:
        shoot(playing, ship)
