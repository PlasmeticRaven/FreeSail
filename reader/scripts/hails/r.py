from lib import *
from freesail.core import replay as R
from freesail.api.session import ship_factory
TWO=('ship: a merchant brig "Anna" of Britain at 49 45 N 5 30 W, bound for Falmouth','ship: a cutter "Bess" of Britain at 49 45.1 N 5 30 W, bound for Falmouth','ship "Anna": intent bound for Falmouth','ship "Bess": intent bound for Falmouth','ship "Anna": order heave to for a watch','ship "Bess": order heave to for a watch')
stage=hasattr(D,'hail_passed')
def logs(w):
    d={'own':[(e.tick,e.kind,e.text) for e in w.log],'director':[(e.kind,e.text) for e in D.log_of(w).entries]}
    for k,h in w.hulls.items(): d[h.ship.name]=[(e.tick,e.kind,e.text) for e in h.log]
    return d
def play(steps):
    w=hove_to_world(); D.set_brief(w,"quiet-passage",source="the test")
    for x in (CREWED,'ship "Nancy": order heave to for a watch')+TWO: assert w.world_order(x).data.get('result')=='done'
    w.run(125); dh=director(w,"a watch")

    if 'player' in steps: w.submit(HAIL); w.run(3)
    if 'say' in steps and stage:
        dh.model=Fake([reply("",call("world_order",text='say as the captain of the Nancy: "And you, sir?"'),call("stand_by",until="a watch"))],loop=False,when_done=Reply())
        w.submit(HAIL); w.run(5)
    if 'direct' in steps and stage: D.direct(w,'say as the captain of the Nancy: "And you, sir?"',by='the director')
    if 'model' in steps:
        did=[]; A=K.station_world(w,"Anna")[1]
        def act(last,_t):
            if len(did)<3: did.append(1); return reply("",call("submit_order",text=f"hail the Bess: word {len(did)}"))
            return Reply()
        h=Harness(A,captain(SamplingPolicy.in_lockstep(60,"notable","urgent"),world=A),Fake([act],loop=True),save=lambda a,b:None); h.model_name,h.door="the fake","runner"; h.start(); w.run(200)
    w.run(60)
    data_=json.loads(json.dumps(w.save())); a=logs(w)
    for road in(R.BY_TRANSCRIPT,R.BY_ACTS):
        try: b=logs(R.replay(data_,ship_factory,road=road))
        except Exception as ex: print(steps,road,'EXC',type(ex).__name__,str(ex)[:300]); continue
        bad=[k for k in a if a[k]!=b.get(k)]; print(steps,road,'same' if not bad else 'DIFFER '+str(bad))
        for k in bad:
            i=next((i for i,(p,q) in enumerate(zip(a[k],b[k])) if p!=q),min(len(a[k]),len(b[k]))); print('    ',k,i,'\n       play  ',str(a[k][i:i+2])[:330],'\n       replay',str(b[k][i:i+2])[:330])
for s in([],['player'],['player','say'],['player','direct'],['model'],['model','player','say']): play(s)
