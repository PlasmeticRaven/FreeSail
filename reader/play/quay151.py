"""A boat pulling for the quay, and home, in ships and winds the builder's test has not. quay151.py SHIP WIND KNOTS HOUR PORT... Plays and prints."""
import os,sys; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play")
from dataclasses import replace
from datetime import datetime
from tests.test_boat_to_the_quay import _scenario,_anchorages
from tests.test_ports import FRIGATE,make_world
from freesail.world import boats as B
from freesail.world.geo import bearing_and_distance as bd
from hands import count
ship,wf,wk,hr=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4])
for pid in sys.argv[5:]:
    try:
        sc=replace(_scenario(*_anchorages()[pid]),wind_from_deg=wf,wind_speed_kn=wk,start_time=datetime(1805,6,10,hr,0)); w=make_world(7,f"data/ships/{ship}.yaml" if isinstance(FRIGATE,str) else type(FRIGATE)(str(FRIGATE).replace("frigate-36",ship)),sc)
        w.run(60); w.submit("let go the best bower"); w.run(300); own=w.own; n=count(w)[1]; capt=w.people.captain.name; e=w.submit("go to the boat")
        if not B.is_boat(w.own): print(f"{pid:16} no boat: {e.text[:120]}"); continue
        b=w.own; w.submit("pull for the quay"); T=0; end="not reached"
        for T in range(150):
            w.run(60); l=[x.text for x in b.log if x.kind=="boat.at_quay"]; m=[x.text for x in b.log if x.kind=="boat.mark" and "lies beyond" in x.text]
            if l or m: end=(l or m)[-1]; break
        off=bd(b.position,w.dealings.ports[pid].shore.position)[1]; w.run(1800); bad=[x.kind for x in b.log if x.kind in("ship.aground","ship.leak","boat.lost")]
        r=[w.submit(t) for t in ("return to the ship",)]; 
        if r[0].kind=="order.rejected": r=[w.submit(t) for t in ("come alongside","out oars","give way")]
        H=None
        for H in range(150):
            w.run(60)
            if str(b.id) not in w.hulls: break
        home=str(b.id) not in w.hulls and w.own is own; c=count(w)
        print(f"{pid:16} {b.ship.name[:22]:22} {T+1:3} min, {off:6.0f} m from the mark | {end[:150]} | half an hour there: {bad or 'no harm'} | home {home} in {H+1} min: {r[0].text[:60] if not home else ''} | heads {n}->{c[1]} twice {len(c[2])} | {w.people.captain.name==capt}")
    except Exception as x: print(pid,type(x).__name__,str(x)[:200])
    sys.stdout.flush()
