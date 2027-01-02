# w675.py TREE PORT: the 108 road-out games on 675: what is said of the water, what the named course meets when steered, and whether it has the water said by the true chart
import sys,os,math,re; S='SCRATCH'; t,port=sys.argv[1:3]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_ports import at_anchor_in,events,THE_SOUND,CARRICK_ROAD
rng=range(0,360)
WINDS=[float(x) for x in sys.argv[3].split(',')]
for wd in WINDS:
  for mn in (3,4,4.5,5.5):
    for mark in ('Ushant','Plymouth') if port=='falmouth' else ('Ushant','Falmouth'):
      res=[]
      for heed in (0,1,2):
        w=at_anchor_in(CARRICK_ROAD if port=='falmouth' else THE_SOUND,heading=wd,wind=wd,start=datetime(1805,6,14,10,0))
        w.submit('get under way'); k=0
        while w.at_anchor and k<4000: w.run(10); k+=10
        w.run(int(mn*60)); at=w.clock.tick; r=w.submit(f'shape a course for {mark}'); wt=(r.data or {}).get('water'); said=r.text
        if heed and not wt: break
        again=''
        if heed: w.submit(f"steer {wt['course_deg']:.0f}")
        end='afloat'; p0=w.position
        for s in range(3000):
            w.run(1)
            if heed==2 and s in(480,960):
                r2=w.submit(f'shape a course for {mark}'); w2=(r2.data or {}).get('water')
                if w2: w.submit(f"steer {w2['course_deg']:.0f}"); again+=f" {w2['course_deg']:.0f}"
                else: again+=' clear'
            g=events(w,'ship.aground')
            if g: end=f'ASHORE {(g[0].tick-at)//60}m '+g[0].text[g[0].text.find('on '):][:40]; break
        res.append(end+again)
      i=said.find('She has water on it'); print(port,wd,mn,mark,'|',' || '.join(res),'|',said[i:] if i>=0 else 'NOTHING: '+said[-160:],flush=True)
