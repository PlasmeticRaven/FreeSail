# ruff: noqa
"""(2) The readers mended "by reading": the director's words on the field at the ship and the wind in a watch, the two doubts, the wind a system would make, and where the next system is drawn about. The first ship 350 km out; then the launch beside her and a brig near her followed."""
import sys
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
from tests.test_crews import world_at
from freesail.api import readings as RD
from freesail.world import orders as O
from freesail.agents import director as D
SHIP=[{"description":"merchant brig","name":"Betsey","nation":"britain","position":{"lat_deg":49.5,"lon_deg":-5.43},"goal":"bound for Falmouth","intent":"bound for Falmouth"}]
w=world_at(49.5,-5.5,climatology=True,ship_x=350000.0,ships=SHIP); w.submit("heave to"); w.run(600)
import re,inspect
fns={n:f for n,f in inspect.getmembers(RD,inspect.isfunction) if n in("_truth_weather","_truth_systems","_weather_systems","_systems_truth")}
sysfn=next((f for n,f in inspect.getmembers(RD,inspect.isfunction) if "the field at the ship" in (inspect.getsource(f) if f.__module__==RD.__name__ else "")),None)
def look(n):
    d=sysfn(w); tw=RD._truth_weather(w); at=w.clock.ship_time.strftime("%Y-%m-%dT%H:%M"); later=w.clock.ship_time.replace(hour=23).strftime("%Y-%m-%dT%H:%M")
    near=f'weather: low "A" radius 300 km at {later} 360 10 975'; start=f'weather: low "B" radius 300 km at {later} 10 10 975'; high=f'weather: high "C" radius 300 km at {later} 360 10 1040'
    dn=[O._doubt_weather(w,x) for x in (near,start,high)]
    dw=[]
    for x in (near,start):
        try: r=D.wind_doubt(w,x) if hasattr(D,"wind_doubt") else None
        except Exception as e: r=repr(e)[:60]
        dw.append(r)
    print(f"== {n}: followed {w.followed}\n   field at the ship: {re.search(r'field at the ship ([0-9.]+)',d['words'])[1]} (at her true place {float(w.systems.pressure_at(w.first_hull.ship_x/1000,w.first_hull.ship_y/1000)):.1f}, at the start {float(w.systems.pressure_at(0.,0.)):.1f}) | wind in a watch: {tw.get('wind_in_a_watch')}\n   centre of the draws {[round(a) for a in w.systems._centre]} | doubt of a low by her {bool(dn[0])} {re.findall(r'put ([0-9]+) km',dn[0] or '')}; of one at the start {bool(dn[1])} {re.findall(r'put ([0-9]+) km',dn[1] or '')}; of a high by her {bool(dn[2])}")
look("aboard"); print("  ",w.submit("go to the launch").text[:60]); w.run(180); look("in the launch"); w.submit("come alongside"); w.run(600); w.follow("Betsey"); w.run(180); look("the brig followed")
