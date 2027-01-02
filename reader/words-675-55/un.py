# un.py WIND MIN MARK: the same road out with the course ordered held, nothing heeded
import sys,os; S='SCRATCH'; t=sys.argv[1]; os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from datetime import datetime
from tests.test_ports import at_anchor_in,events,CARRICK_ROAD
wd,mn,mark=float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]; w=at_anchor_in(CARRICK_ROAD,heading=wd,wind=wd,start=datetime(1805,6,14,10,0)); w.submit('get under way')
while w.at_anchor: w.run(10)
w.run(int(mn*60)); at=w.clock.tick; w.submit(f'shape a course for {mark}')
for s in range(300):
    w.run(10)
    if events(w,'ship.aground'): break
g=events(w,'ship.aground'); print(t,wd,mn,mark,f'ASHORE {(g[0].tick-at)}s '+g[0].text[30:80] if g else 'afloat')
