"""Another ship's broadside in a captain's own picture, by the WebGL view, to lay two trees side by
side (Report-Package135.md, step 9, section 18; the lead's nudge 363).

A French ship lies close by with her side to us. Every gun of that side is kept by her battery as
fired at one tick, and the picture is taken then, three seconds after and eight. Run from the
folder of each tree in turn, with this file's own path:

    PYTHONPATH=. python flash_pair.py OUT [kind] [cables] [hour]
"""

import sys
from datetime import datetime
from pathlib import Path

import freesail
from freesail import units
from freesail.agents.pictures import SHIP, Seat
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.ui.painter import Painter
from freesail.world.crews import promote
from freesail.world.geo import bearing_and_distance, destination
from tests.test_brains import FRIGATE, put

given = sys.argv[1:] + ["", "brig-sloop", "0.75", "12"][len(sys.argv) - 1 :]
out, kind, cables, hour = Path(given[0] or "."), given[1], float(given[2]), int(given[3])
out.mkdir(parents=True, exist_ok=True)
print(freesail.__file__)
world = make_world(
    7,
    FRIGATE,
    Scenario(
        start_time=datetime(1805, 6, 12, hour, 0),
        wind_from_deg=270.0,
        wind_speed_kn=10.0,
        gustiness=0.0,
        variability=0.0,
        position={"lat_deg": 49.5, "lon_deg": -5.5},
        region="channel-west",
        ports=["falmouth", "plymouth", "brest"],
        nation="britain",
    ),
)
heading = units.rad_to_deg(world.ship.heading)
off = destination(world.position, (heading + 300.0) % 360.0, cables * units.CABLE)
place = {"lat_deg": off.lat_deg, "lon_deg": off.lon_deg}
other = put(world, kind, "france", place, "", intent="bound for Brest", name="Lynx")
promote(world, other)
world.run(61)
ship = other.crew.ship
to_us = bearing_and_distance(other.position, world.position)[0] - units.rad_to_deg(ship.heading)
side = "starboard" if to_us % 360.0 < 180.0 else "larboard"
guns = [g for g in ship.guns.values() if g.side == side]
fired = world.clock.tick
for gun in guns:
    ship.extra["battery"]._round(gun.id, fired, False)
print(f"{len(guns)} guns of her {side} side")
painter = Painter(gl=True, wait_s=60)
try:
    seat = Seat(None, str(getattr(world.own, "id", "own")), "captain")
    for more in (0, 3, 5):
        if more:
            world.run(more)
        stamp = units.time_stamp(world.clock.ship_time)
        picture = painter.paint_for(world, seat, SHIP, "90", stamp)
        if isinstance(picture, str):
            print(picture)
            continue
        file = out / f"{kind}-{hour:02d}h-{world.clock.tick - fired}s.png"
        file.write_bytes(picture.data)
        print(file)
finally:
    painter.close()
