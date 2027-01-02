# come675.py TREE PORT WIND: the road out, the named course steered: has the answer the words of coming round, how she goes to it, where she is when steady on it and what water it has from there, her end; and the end if asked once more when round
import sys,os,math; S='SCRATCH'; t,port,wd=sys.argv[1],sys.argv[2],float(sys.argv[3]); os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_ports import at_anchor_in,events,THE_SOUND,CARRICK_ROAD
from freesail.world.geo import bearing_and_distance as bd
from freesail.orders import navigation as N
for mn in (3,4,4.5,5.5):
  for mark in ('Ushant','Plymouth') if port=='falmouth' else ('Ushant','Falmouth'):
    out=[]
    for again in (0,1):
      w=at_anchor_in(CARRICK_ROAD if port=='falmouth' else THE_SOUND,heading=wd,wind=wd,start=datetime(1805,6,14,10,0)); w.submit('get under way'); k=0
      while w.at_anchor and k<4000: w.run(10); k+=10
      w.run(int(mn*60)); at=w.clock.tick; r=w.submit(f'shape a course for {mark}'); wt=(r.data or {}).get('water')
      if not wt: break
      words='if she comes round' in r.text; c=wt['course_deg']; W,acc,_=N._water_by_the_chart(w.ship); said=W(acc,math.radians(c))/1852; p=w.position
      a=w.submit(f'steer {c:.0f}').text; how='wear' if 'worn' in a else 'tack' if 'put about' in a or 'going about' in a else 'gybe' if 'gybe' in a else 'held' if 'held' in a else 'helm'
      n0=len(w.log); rd=None; end='afloat'; then=''
      for s in range(10,3001,10):
        w.run(10)
        if rd is None and abs((math.degrees(w.ship.dyn.heading)-c+180)%360-180)<5 and N.manoeuvre_in_hand(w.ship) is None and N.COURSE_PENDING not in w.ship.extra:
            W,acc,_=N._water_by_the_chart(w.ship); rd=(s,round(bd(p,w.position)[1]/185.2,1),round(min(W(acc,math.radians(c))/1852,9),2))
            if again:
                q=w.submit(f'shape a course for {mark}'); w2=(q.data or {}).get('water'); then=' again: '+('clear' if not w2 else f"{w2['course_deg']:.0f} {'words' if 'if she comes round' in q.text else ''}")
                if w2: w.submit(f"steer {w2['course_deg']:.0f}")
        g=events(w,'ship.aground')
        if g: end=f'ASHORE {(g[0].tick-at)//60}m'; break
      turned=sorted({e.kind for e in list(w.log)[n0:] if e.kind in('ship.wore','ship.tacked','ship.missed_stays')}) if not again else ''
      out.append((rd,end,then,turned))
    if out: print(port,wd,mn,mark,'| WORDS' if words else '| none ',how,'%.0f said %.2f'%(c,min(said,9)),'| steady(s,cables,water nm)',out[0][0],out[0][3],out[0][1],'|',out[1][1],out[1][2],flush=True)
