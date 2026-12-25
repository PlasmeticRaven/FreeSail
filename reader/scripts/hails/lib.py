import sys,os,json,tempfile
sys.path.insert(0,os.getcwd())
from pathlib import Path
from freesail.agents import Fake,Harness,Reply,SamplingPolicy,call,reply
from freesail.agents import director as D, tools as T
from freesail.agents.agent import captain,officer
from freesail.core import replay
from freesail.world import crews as K
from freesail.ui.server import Driver
from tests.test_crews import hove_to_world
from tests.test_director import seat_director
NEVER=100000
ON=SamplingPolicy.in_lockstep(NEVER,"notable","urgent")
HAIL="hail the brig: what ship is that?"
NANCY='ship: a merchant brig "Nancy" of Britain at 49 30.2 N 5 30 W, bound for Falmouth'
CREWED=NANCY+", intent: bound for Falmouth"
def make(which="crewed",more=()):
    w=hove_to_world(); D.set_brief(w,"quiet-passage",source="the test")
    for x in (CREWED if which=="crewed" else NANCY,'ship "Nancy": order heave to for a watch',*more):
        e=w.world_order(x); assert e.data.get("result")=="done",e.text
    w.run(125); return replay.write_checkpoint(w,Path(tempfile.mktemp(suffix='.ckpt')))
def load(p): return replay.read_checkpoint(p)[1]
def sb(u): return reply("",call("stand_by",until=u))
def director(w,u,n=2):
    h=seat_director(w,Fake([sb(u)],loop=False,when_done=Reply()),every=NEVER); w.run(n); return h
def again(w,dh,u,word="carry on"):
    dh.model=Fake([sb(u)],loop=False,when_done=Reply()); D.player_word(w,word); w.run(2); assert dh.agent.standing_by,u
def rearm(dh,u): dh.model=Fake([sb(u)],loop=True)
def seat(hull,station,act):
    h=Harness(hull,station(ON,world=hull),Fake([act],loop=True),save=lambda a,b:None); h.model_name,h.door="the fake","runner"; h.start(); return h
def told_officer(w,key="speak that brig",order=HAIL):
    def act(last,_t):
        if key in str(last.get("word") or ""): return reply("",call("submit_order",text=order),call("stand_by",until="a watch"))
        return sb("a watch")
    return seat(w,officer,act)
def data(h): return [t.content for t in h.turns if t.role=="data" and "tick" in t.content]
def results(h): return [t.content for t in h.turns if t.role!="data" or "tick" not in t.content]
def woke(h,since): return [t for t in data(h) if int(t["tick"])>=since]
def clock(w): return w.clock.ship_time.strftime("%H:%M:%S")
def driver(w):
    d=Driver(w); d.hold(); d.emit_snapshot=lambda *a,**k:None; return d
