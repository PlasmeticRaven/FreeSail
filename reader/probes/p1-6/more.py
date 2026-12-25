# the standing marks from a second side and range; and threads on the tide's table
import sys,threading,random; sys.path[:0]=["."]
from freesail.world.tide import load_tide
from freesail.world.geo import Position
T=load_tide(); ref={}; err=[]; sys.setswitchinterval(1e-5)
def run(k):
    r=random.Random(k)
    try:
        for _ in range(6000):
            p=Position(48.6+r.randrange(40)*.01+.005,-4.2+r.randrange(40)*.01+.005); v=T.constants_at(p); o=ref.setdefault((p.lat_deg,p.lon_deg),v)
            if o!=v: err.append((p,o,v))
    except Exception as e: err.append(e)
ts=[threading.Thread(target=run,args=(k,)) for k in range(4)]; [t.start() for t in ts]; [t.join() for t in ts]
print("four readers of the tide's one table, 24,000 asks over 1,600 cells (it empties itself past 256):",len(err),"errors or differing answers")
