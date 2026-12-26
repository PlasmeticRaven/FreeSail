# each question asked, the whole world laid beside itself before and after: people, random streams, logs, inputs, everything a save or a checkpoint holds
import sys,os,pickle,hashlib,json,random; sys.path.insert(0,os.getcwd())
from datetime import datetime
from freesail.api.session import make_world
from freesail.core.world import Scenario
from freesail.world import reports as RP, knowledge as KN
from freesail.agents import watches as WA
from freesail.agents.seat import seat_player
from tests.test_brains import FRIGATE
def snap(o,depth=0,seen=None):
    seen={} if seen is None else seen
    if isinstance(o,(int,float,str,bool,bytes,type(None))): return repr(o)
    if id(o) in seen: return f'<{seen[id(o)]}>'
    seen[id(o)]=len(seen)//2; seen[('keep',id(o))]=o
    if isinstance(o,random.Random): return str(hash(o.getstate()))
    if isinstance(o,dict): return '{'+','.join(snap(k,depth+1,seen)+':'+snap(v,depth+1,seen) for k,v in o.items())+'}'
    if isinstance(o,(list,tuple)) or type(o).__name__=='deque': return '['+','.join(snap(x,depth+1,seen) for x in o)+']'
    if isinstance(o,(set,frozenset)): return '('+','.join(sorted(repr(x) if isinstance(x,(str,int,tuple)) else type(x).__name__ for x in o))+')'
    if type(o).__module__.startswith('numpy'):
        try: return hashlib.sha1(o.tobytes()).hexdigest()
        except Exception: return str(getattr(o,'state',type(o)))
    if hasattr(o,'bit_generator'): return str(o.bit_generator.state)
    if type(o).__module__.startswith('freesail'):
        d=dict(getattr(o,'__dict__',{}) or {}); 
        for c in type(o).__mro__:
            for k in getattr(c,'__slots__',()) or ():
                if hasattr(o,k): d[k]=getattr(o,k)
        return type(o).__name__+snap(d,depth+1,seen)
    return type(o).__name__
sys.setrecursionlimit(100000)
for hour in(10,23):
  for scene in('deck','below','asleep','seat'):
    w=make_world(7,FRIGATE,Scenario(start_time=datetime(1805,6,12,hour,0),wind_from_deg=270.0,wind_speed_kn=14.0,gustiness=0.0,variability=0.0,position={'lat_deg':49.5,'lon_deg':-5.5},region='channel-west',ports=['falmouth'],nation='britain'))
    w.submit('set plain sail')
    if scene=='seat': seat_player(w,'officer',door='browser')
    if scene!='deck': w.submit('go below')

    scene=='asleep' and w.submit('turn in'); w.run(3900 if scene=='asleep' else 1200); scene=='asleep' and print(w.submit('turn in').text[:60]); [w.run(600) for _ in range(12) if scene=='asleep' and not KN.is_asleep(w,w.people.captain)]; cap=w.people.captain; r=[]
    for n,q in(('is_asleep',lambda:KN.is_asleep(w,cap)),('effective_place',lambda:w.people.effective_place(cap)),('asleep or below',lambda:RP._captain_asleep_or_below(w)),('held_officers',lambda:WA.held_officers(w))):
        a=snap(w); assert snap(w)==a,'the snapshot is not steady'; x=q(); r.append((n,str(x)[:24],'NOTHING CHANGED' if snap(w)==a else 'CHANGED'))
    print(hour,scene,len(a)//1000,'kB of world',r)
# the snapshot can see a change: a watch-keeper's `up` set by the like question asked of another
p=next(p for p in w.people.people if p.watch and p is not cap); p.up=True; w.run(1); p.up=True; a=snap(w); [setattr(w.clock,'tick',w.clock.tick)]; w.people._asleep(p); print('asked of',p.name,'instead of the captain: changed',snap(w)!=a,'up',p.up)
