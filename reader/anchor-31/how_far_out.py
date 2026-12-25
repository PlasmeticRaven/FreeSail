# ruff: noqa
"""Not hostile ports: of the places within the reach of the road but not going in, where is the land beyond three miles, so that only 'gone in' speaks?"""
from freesail import units
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.world.geo import bearing_and_distance as bd, destination
import freesail.world.squadrons as Q, types
N=units.NAUTICAL_MILE; done=set()
for s in ("prize-home","portugal","biscay-north","biscay-south","st-malo","strait","channel-east"):
    try: sf=load_scenario(f"data/scenarios/{s}.yaml"); w=make_scenario_world(sf); begin(w,sf)
    except Exception as e: print(s,repr(e)[:80]); continue
    for pid,p in sorted(w.ports.ports.items()):
        if pid in done: continue
        done.add(pid); r=p.outer_road.position; out=[]
        for b in range(0,360,15):
            for d in (0,1.0,1.9):
                at=destination(r,b,d*N); dep=w.chart.depth_at(at)
                if dep and dep>8 and Q._sea_room_nm(w,at)>=3 and Q._in_a_port(w,types.SimpleNamespace(position=at,nation="britain")): out.append((b,d))
        print(pid,w.ports.stance(p,"britain"),"land from the road %.1f"%Q._sea_room_nm(w,r),"places where the land is not close and he 'is gone in':",len(out),out[:4])
