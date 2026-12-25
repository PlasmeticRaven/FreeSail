# a shipped day that begins with a set, sailed: every time the mend lays a way for a ship is marked, and each ship's place is printed each hour.  day.py NAME HOURS
import sys,time,hashlib; sys.path.insert(0,'.')
from freesail.world import squadrons as Q
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
n,H=sys.argv[1],int(sys.argv[2]); sf=load_scenario(f'data/scenarios/{n}.yaml'); w=make_scenario_world(sf); begin(w,sf); marks=[]
def wrap(name,said):
    f=getattr(Q,name,None)
    if f is None: return
    def g(*a,**k):
        b=a[1]; was=list(b.plan or []); r=f(*a,**k)
        if list(b.plan or [])!=was: marks.append((w.clock.tick,said,b.name,was,b.plan[:2])); print('   LAID',marks[-1],flush=True)
        return r
    setattr(Q,name,g)
wrap('_lay_her_own_way','lays')
lv=Q.Squadron.leave
def leave(self,world,vid,why=''): print('   LEAVES',w.clock.tick,vid,why,flush=True); return lv(self,world,vid,why)
Q.Squadron.leave=leave
print(n,[(q.name,q.commander,len(q.members)) for q in w.squadrons.sets],flush=True); t=time.time(); h=hashlib.sha256()
for hr in range(1,H+1):
    for _ in range(60): w.run(60)
    for v in w.vessels.vessels: h.update(repr((v.id,round(v.position.lat_deg,7),round(v.position.lon_deg,7),v.state,v.done)).encode())
    print(hr,'ships',len(w.vessels.vessels),'sets',[len(q.members) for q in w.squadrons.sets],'laid',len(marks),'sum',h.hexdigest()[:12],'log',w.log.digest()[:12],round(time.time()-t),'s',flush=True)
