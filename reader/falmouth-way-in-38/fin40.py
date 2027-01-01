# fin40.py TREE WHAT : into Falmouth; `pilot` given the conn a mile south of the outer road, `captain` under her own rules captain from four miles SSE with no pilot taken
import sys,os,json; S='SCRATCH'; t,what=sys.argv[1:3]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_ports import world_at,_pilot_aboard,events
from freesail.world.geo import bearing_and_distance
R={}
for wd in ((45,67,90,112,135,0,180,225,270,315) if what=='pilot' else (0,45,90,135,180,225,270,315)):
    for h in (6,10,14):
        for ship in (('frigate-36',) if what=='pilot' else ('topsail-schooner','frigate-36')):
            kw=dict(ship=f'data/ships/{ship}.yaml',wind=float(wd),start=datetime(1805,6,14,h,0),ports=['falmouth'])
            if what=='pilot': w=world_at({"lat_deg":50.1211,"lon_deg":-5.0333},heading=0.0,speed=4.0,**kw); _pilot_aboard(w); w.submit('set plain sail'); w.submit('let the pilot take her in'); N=240
            else: w=world_at({"lat_deg":50.06,"lon_deg":-5.0},heading=340.0,speed=4.0,**kw); w.submit('set plain sail'); w.captain.set_intent('bound for Falmouth'); N=360
            rock=w.chart.feature('black-rock-falmouth').position; near=9e9; end=None
            for k in range(N):
                w.run(60); near=min(near,bearing_and_distance(w.position,rock)[1])
                if events(w,'ship.aground'): end='aground: '+events(w,'ship.aground')[0].text[:95]; break
                if what=='pilot' and events(w,'port.pilot_berth'): end='berth'; break
                if what=='captain' and w.at_anchor and w.position.lat_deg>50.155: end='in the road'; break
            end=end or ('waits at anchor' if w.at_anchor else 'at sea'); wt=[e.text[:170] for e in events(w,'port.pilot_waits')][:1]
            R[f'{wd}|{h}|{ship}']=(end,k+1,round(near)); print(t,what,wd,h,ship,end,k+1,'min; rock',round(near),'m',round(w.position.lat_deg,3),wt if 'wait' in end else '',flush=True)
json.dump(R,open(f'{S}/out40/{t}-{what}.json','w'))
