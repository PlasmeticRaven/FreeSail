# ruff: noqa
"""Are the rulings right? 'one': one game at one tick, something done with the clock stopped between two leavings: still one file? 'two': two games alike but for one thing: two files, and if not, what is lost? python rulings.py (beside names.py of names-40)"""
from names import *
from freesail.agents import Harness, SamplingPolicy, Fake, Reply
from tests.test_ship_lost_in_the_replay import make_station
def seat(w,s,policy=300,**k):
    h=Harness(w,make_station(w,s,SamplingPolicy.in_lockstep(policy,"urgent")),Fake([Reply()],loop=True)); h.budget_tokens=k.get("budget_tokens"); h.model_name,h.door,h.save_fn="a model","runner",lambda *_:None; h.start(); return h
def base(policy=300,first=W,second=L,**k):
    w=hove_to_world(); seat(w,first,policy,**k); seat(w,second); w.submit("fill away"); w.run(60); return w
def one(name,do,w=None,a=W,b=L):
    w=w or base(); d=Path(tempfile.mkdtemp()); p=leaves(w,d,a); x=json.loads(p.read_text())
    try: s=do(w)
    except Exception as e: print("one |",name,"NOT DONE",type(e).__name__,str(e)[:140]); return
    y=json.loads(json.dumps(w.save())); q=leaves(w,d,b)
    print("one |",name,"|","one file" if p==q else "A SECOND FILE","| changed:",[k for k in x if x[k]!=y.get(k)]+["agent."+k for u,v in zip(x["agents"],y["agents"]) for k in u if u[k]!=v.get(k)],"|",str(getattr(s,"text",s))[:70],flush=True)
def two(name,a,b,at=L):
    d=Path(tempfile.mkdtemp()); p=leaves(a,d,at); x=json.loads(p.read_text()); q=leaves(b,d,at); y=json.loads(q.read_text())
    print("two |",name,"|","WRITTEN OVER" if p==q else "two files","| differ:",[k for k in x if x[k]!=y.get(k) and k!="sail_salt"]+["agent."+k for u,v in zip(x["agents"],y["agents"]) for k in u if u[k]!=v.get(k)],flush=True)
one("nothing",lambda w:"")
one("an order",lambda w:w.submit("heave the lead"))
one("a standing order given",lambda w:w.submit('standing order "my own": every hour, heave the lead'))
def withbook():
    w=base(); w.submit('standing order "my own": every hour then heave the lead'); return w
one("a standing order given, by the clock",lambda w:w.submit('standing order "my own": every hour then heave the lead'))
one("a standing order belayed",lambda w:w.submit('belay the standing order "my own"'),withbook())
one("a standing order struck",lambda w:w.submit('strike the standing order "my own"'),withbook())
one("a mark on the chart",lambda w:mark(w,"kelp"))
def m():
    w=base(); mark(w,"kelp"); return w
one("a mark rubbed out",lambda w:setattr(w,"chart_marks",[]),m())
def re(w): w.agents[W].reseat(Fake([Reply()],loop=True),identity="another",door="runner"); return "reseated"
one("seated again by another",re)
one("seated again, and leaves again",re,b=W)
one("a world order",lambda w:w.world_order('ship: a merchant brig "X" of Britain at 49 30 N 5 29 W, bound for Falmouth'))
one("a person bound to a station",lambda w:w.world_order("person: Mr Ward comes aboard as surgeon"))
def third(w): seat(w,"captain"); return "a third seated"
one("a third station seated",third)
def br(w):
    from freesail.agents import director; director.set_brief(w,"hard weather and no mercy"); return "brief"
one("the director's brief changed",br)
two("how often a station is asked, 300 s or 600",base(300),base(600))
two("the budget a station is seated with",base(300,budget_tokens=50000),base(300,budget_tokens=90000))
def again(n):
    w=base(); d=Path(tempfile.mkdtemp()); p=leaves(w,d); g,_=replay.load_report(p,ship_factory); h=g.agents[W]; h.reseat(Fake([Reply()],loop=True),identity=n,door="runner"); h.model_name=n; return g
two("which model took the station again",again("one"),again("two"))
