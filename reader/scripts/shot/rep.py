# the lot by replay: who was hurt, in what order, by play | by the acts | by the transcript | by the checkpoint and run on. rep.py <stem>
import sys,os,json; sys.path.insert(0,os.getcwd())
from freesail.core import replay as R
from freesail.api.session import ship_factory
from freesail.combat import hits as H
rh=H.hit_man; L=[]
def hm(ship,s,killed,rng,tick,how=''): L.append([tick,ship.name,s.id,bool(killed),how]); return rh(ship,s,killed,rng,tick,how)
H.hit_man=hm
from freesail.combat import small_arms
f=sys.argv[1]; played=[[x[0],x[1],x[5],x[8],x[9]] for x in json.load(open(f+'.hurt'))]
d=json.load(open(f+'.json')); lg={}
for r in(R.BY_ACTS,R.BY_TRANSCRIPT):
    L.clear(); y=R.replay(d,ship_factory,road=r); lg[r]=(y.log.digest(),[q.log.digest() for q in y.hulls.values()]); print(r,'the hurt the same as played',L==played,len(L),len(played))
    a=len(L); y.run(600); lg[r]+=(L[a:],y.log.digest())
L.clear(); g,rep=R.load_report(f+'.json',ship_factory); print(rep.how,'log same',(g.log.digest(),[q.log.digest() for q in g.hulls.values()])==lg[R.BY_ACTS][:2]); g.run(600); print('ten minutes on: hurt',len(L),'same on all three',L==lg[R.BY_ACTS][2]==lg[R.BY_TRANSCRIPT][2],g.log.digest()==lg[R.BY_ACTS][3])
