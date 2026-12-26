# ruff: noqa
"""Two games alike but for one of the client's four things: one file or two, and all that differs between the saves and between what the two checkpoints open as. python client.py (beside names.py)"""
from names import *
from freesail.agents import Harness, SamplingPolicy
from tests.test_ship_lost_in_the_replay import make_station
def base(**k):
    w=hove_to_world()
    for s in (W,L):
        h=Harness(w,make_station(w,s,SamplingPolicy.in_lockstep(300,"urgent")),Fake([Reply()],loop=True)); h.model_name,h.door,h.save_fn="a model","mcp",lambda *_:None
        for a,b in k.items(): setattr(h,a,b)
        h.start()
    w.submit("fill away"); w.run(1200); return w
def flat(x,p=""):
    if isinstance(x,dict): return {k2:v2 for k,v in x.items() for k2,v2 in flat(v,p+"."+str(k)).items()}
    if isinstance(x,list): return {k2:v2 for k,v in enumerate(x) for k2,v2 in flat(v,p+"."+str(k)).items()}
    return {p:x}
for k,a,b in (("budget_tokens",50000,90000),("reserve_tokens",1000,4000),("door_note","one client's words","another's"),("stand_by_ends_turn",True,False)):
    d=Path(tempfile.mkdtemp()); p=leaves(base(**{k:a}),d,L); x=flat(json.loads(p.read_text())); q=leaves(base(**{k:b}),d,L); y=flat(json.loads(q.read_text()))
    print(k,"| one file" if p==q else "| two files",[(n,str(x.get(n))[:60],str(y.get(n))[:60]) for n in sorted(set(x)|set(y)) if x.get(n)!=y.get(n) and "sail_salt" not in n][:12],flush=True)
