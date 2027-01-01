# a shipped scenario played HOURS hours as shipped: its logs' digests; how often the game itself asked for a sail by words, and how often the exact words changed the answer; and at every five minutes, each sail in sight named by the lookout's own words, old rule and new. sweep31.py NAME HOURS OUT
import sys,os,json,hashlib,collections; sys.path.insert(0,os.getcwd())
import freesail.api.sail_keys as K, freesail.core.world as CW
class _S: token_hex=staticmethod(lambda n:'ab'*n)
K.secrets=_S; CW.rules_fingerprint=lambda *a:'the same'
from freesail.world.scenarios import load_scenario,make_scenario_world,begin
from freesail.world.lookout import Lookout
from freesail.core import replay
name,hours,out=sys.argv[1],float(sys.argv[2]),sys.argv[3]
new=hasattr(Lookout,'_said_exactly'); ON=True; asked=[0,0]; changed=[]; probing=False
if new:
    real=Lookout._said_exactly
    def ex(self,pool,said,heading):
        if not ON: return pool
        got=real(self,pool,said,heading)
        if not probing:
            asked[0]+=1
            if pool:
                a,b=(min(p,key=lambda s:s.distance_m).feature.modern for p in(pool,got))
                if a!=b: asked[1]+=1; changed.append([w.clock.tick,repr(said)[:200],a,b])
        return got
    Lookout._said_exactly=ex
sf=load_scenario(f'data/scenarios/{name}.yaml'); w=make_scenario_world(sf); begin(w,sf); T=collections.defaultdict(lambda:[0,0,0,0,0]); ex_lost=[]; was=[]; most=0
def words(i):
    kind=(i.get('known') or 'a sail').split(',')[0].split(';')[0]; r,b,d=i['relative'],i['bearing'],i['estimate']
    return {'all he says':f'{kind} {r}, bearing {b}, distant {d}','kind and quarter':f'{kind} {r}','kind and bearing':f'{kind} bearing {b}','a sail and quarter':f'a sail {r}','a sail and bearing':f'a sail bearing {b}','a ship and quarter':f'a ship {r}'}
def probe(items,age):
    global ON,probing
    if not new: return
    probing=True; W=[(i['id'],words(i)) for i in items]; L=w.lookout
    for id,ws in W:
        for k,t in ws.items():
            if sum(x[k]==t for _,x in W)>1: continue   # the same words of two: nobody could tell
            r=[]
            for ON_ in(False,True): ON=ON_; s=L.sail_named(t,w); r.append(s is not None and str(s.feature.modern))
            ON=True
            if age and not any(str(s.feature.modern)==id for s in L.sightings): continue
            c=T[f'{k}, {age} s old' if age else k]; c[0]+=1; o,n=r[0]==id,r[1]==id; c[1]+=o; c[2]+=n; c[3]+=o and not n; c[4]+=n and not o
            if o and not n and len(ex_lost)<12: ex_lost.append([w.clock.tick,age,t,id,r[1]])
    probing=False
try:
    for k in range(int(hours*12)):
        w.run(300); it=(w.readings.get('strangers') or {}).get('items') or []; most=max(most,len(it))
        if len(it)>=2: probe(it,0)
        if len(was)>=2: probe(was,300)
        was=json.loads(json.dumps(it,default=str))
    err=''
except Exception as e: err=f'{type(e).__name__}: {e}'
st=hashlib.sha256(replay.checkpoint_bytes(w).replace(b'scratchpad/g1',b'scratchpad/g0').replace(b'scratchpad/g2',b'scratchpad/g0')).hexdigest()[:16]
json.dump(dict(name=name,tick=w.clock.tick,hulls={str(k):h.log.digest()[:16] for k,h in w.hulls.items()},state=st,most=most,asked=asked,changed=changed[:20],T=T,lost=ex_lost,err=err,log=[[e.tick,e.kind,e.text] for e in w.log] ),open(out,'w'))
