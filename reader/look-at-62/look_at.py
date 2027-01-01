# ruff: noqa
"""`look at` in an ordinary game: with the ship followed, another ship, and from the boat."""
import sys
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
from tests.test_crews import world_at
from freesail.world.ships import vessel_from_spec
from freesail.world.geo import destination
w=world_at(49.5,-5.5,climatology=True); w.submit("set plain sail"); w.submit("heave to"); w.run(60)
w.vessels.serial+=1; w.vessels.add(vessel_from_spec(w,{"description":"merchant brig","name":"Betsey","nation":"britain","position":destination(w.position,90.0,3*1852.0),"goal":"bound for Falmouth","intent":"bound for Falmouth"},w.vessels.serial)); w.run(60)
def go(n):
    f=w.first_hull; was=(f.ship_x,f.ship_y,f._position,len(w.inputs),w.log.digest())
    try: r=w.look_at("49 50 N 12 30 W").text
    except Exception as e: r=f"{type(e).__name__}: {e}"
    print(f"  {n}: {r[:110]} | nothing moved or written: {was==(f.ship_x,f.ship_y,f._position,len(w.inputs),w.log.digest())}")
go("aboard"); w.follow("Betsey"); go("another followed"); w.follow("the ship"); w.submit("go to the launch"); w.run(60); go("in the boat")
