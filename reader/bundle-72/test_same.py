# ruff: noqa
import sys; from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from test_join import *  # noqa
for n in ("test_save","test_again"): globals().pop(n)
from freesail.agents import tools
def show(v,what):
    data=json.loads(json.dumps(v.save())); a=[(e.tick,e.text[:75]) for e in D.log_of(v).entries]
    for r in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        b=[(e.tick,e.text[:75]) for e in D.log_of(replay.replay(data,ship_factory,road=r)).entries]; print("  ",what,r,"same",a==b); [print("      play",x,"| replay",y) for x,y in zip(a+[None]*3,b+[None]*3) if x!=y][:6]
def test_it(tmp_path):
    u=Under(tmp_path); u.g.driver.tick(61); held(u,ORDER); p=Path(u.g.driver.save("waiting").data["path"]); v=sw(p); g=Game(tmp_path,world=v); print(); print(tools.call(v,"director","world_order",{"text":ORDER})[:80]); g.driver.tick(30); show(v,"after a load, by a bare call")
    v=sw(p); g=Game(tmp_path,world=v); h=v.agents["director"]; h.model=Fake([reply("",call("world_order",text=ORDER)),Reply()],loop=False,when_done=Reply()); h.add_word("Say on.","the test"); g.driver.tick(1); print("by its own reply: released",v.agents[OFFICER].agent.released,"at",v.clock.tick); g.driver.tick(EVERY+30); print("  released",v.agents[OFFICER].agent.released); show(v,"after a load, by its own reply")
def test_control(tmp_path):
    u=Under(tmp_path); u.g.driver.tick(61); w=u.g.world; u.desk.clock=None; d=seat_director(w,Fake([Reply()],loop=False,when_done=Reply())); u.g.driver.tick(5); print("\n control",tools.call(w,"director","world_order",{"text":ORDER})[:60]); u.g.driver.tick(30); show(w,"no load at all, by a bare call")
