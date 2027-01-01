import sys,os,glob; S='SCRATCH'; os.chdir(S+'/c1'); sys.path.insert(0,os.getcwd())
# every reload of a leg book in the game played: orders kept, and whether their meaning is the same mark
from freesail.world import captains as C
import re
from freesail.world.scenarios import begin,load_scenario,make_scenario_world
old=C.Captain._reload_leg_book; prev={}; seen={}
def new(self):
    rt=getattr(self.world,'standing',None); b={r.text:(r.next_due_tick,r.name) for r in (rt.book.rules if rt else []) if r.book==self.state}
    leg=self.legs[self.leg_i] if self.legs and self.leg_i<len(self.legs) else None
    lk=(leg.words,round(leg.position.lat_deg,4),round(leg.position.lon_deg,4)) if leg else None
    old(self)
    a={r.text:(r.next_due_tick,r.name) for r in (rt.book.rules if rt else []) if r.book==self.state}
    pk=prev.get(id(self)); prev[id(self)]=lk; t=self.world.clock.tick
    for x,(d,n) in a.items():
        if x in b and d is not None:
            k=(n,x[:110]); s=seen.setdefault(k,[0,0,0]); s[0]+=1
            if d<=t: s[1]+=1
            if pk and lk and pk[1:]!=lk[1:] and lk[0] in x: s[2]+=1; print('SAME WORDS, ANOTHER MARK',pk,lk,x[:120])
C.Captain._reload_leg_book=new
for g,h in (('merchant-passage',20),('naval-cruise',12),('falmouth-to-corunna',24),('merchant-schooner-plymouth',10),('squadron',3),('merchant-intent',24)):
    sf=load_scenario(f'data/scenarios/{g}.yaml'); w=make_scenario_world(sf); begin(w,sf); w.run(h*3600); print(g,len(w.log),flush=True)
for k,v in seen.items(): print('kept',v[0],'already due',v[1],'mark moved',v[2],k)
