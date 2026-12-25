# ruff: noqa
"""Where a British captor is 'gone in', port by port, along the line from sea through the road to the mooring, on the build on the path.
Also: a nation nobody named; and the land's own rule where the word is silent."""
import sys, types
from freesail import units
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.world.geo import bearing_and_distance as bd, destination
import freesail.world.squadrons as Q
N=units.NAUTICAL_MILE
for region,sf_name in (("channel","prize-home"),("portugal","portugal"),("biscay","biscay-north"),("biscay-south","biscay-south")):
    sf=load_scenario(f"data/scenarios/{sf_name}.yaml"); w=make_scenario_world(sf); begin(w,sf); ports=w.ports.ports
    def word(at,nation="britain"):
        b=types.SimpleNamespace(position=at,nation=nation)
        if hasattr(Q,"_in_a_port"):
            p=Q._in_a_port(w,b); return p.id if p else ""
        p=next((p for p in w.dealings.ports.values() if Q._within(p,at,1.0)),None); return p.id if p else ""
    print("==",sf_name,w.clock.ship_time.date(),len(ports))
    for pid,p in sorted(ports.items()):
        road,moor=p.outer_road.position,p.anchorage.position; back,_=bd(moor,road); L=bd(road,moor)
        line=[]
        for d in (-4,-3,-2.1,-1.9,-1,0): line.append((d,word(destination(road,back,-d*N))==pid))
        mid=[(round(f*L[1]/N,1),word(destination(road,L[0],f*L[1]))) for f in (.25,.5,.75,1)]
        try: st=w.ports.stance(p,"britain")
        except Exception as e: st=repr(e)
        print(f"  {pid:14} {st:9} reach {p.reach_nm} road to mooring {L[1]/N:.1f} | seaward",[d for d,x in line if x],"| inward",[m for m in mid if m[1]!=pid] and mid)
    for n in ("",None,"a nation unknown"):
        try: print("   nation",repr(n),repr(word(next(iter(ports.values())).outer_road.position,n)))
        except Exception as e: print("   nation",repr(n),"RAISES",repr(e)[:120])
