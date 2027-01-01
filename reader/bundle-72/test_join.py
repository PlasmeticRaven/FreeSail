# ruff: noqa
"""31ed1ebdc: a seated director's order across a save in the wait: by the checkpoint, the transcript, the acts, and the console's replay; told once; then said again, at the same second and later; gone on with, saved and opened again."""
import sys,json,argparse,io
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from test_wait import *  # noqa
globals().pop("test_it",None)
from test_agent_api import Game
from freesail.ui import console
def held(u,*texts):
    w=u.g.world; d=seat_director(w,Fake([reply("",*[call("world_order",text=x) for x in texts]),Reply()],loop=False,when_done=Reply()))
    for _ in range(6):
        if u.desk._stand_downs: break
        u.g.driver.tick(EVERY)
    return d
def inputs(w): return [{k:v for k,v in e.items() if k!="by"} for e in w.inputs if "after_last_word" in e]
def told(w): h=w.agents.get("director"); return [n[:60] for n in h.agent.notices if "was held for" in n] if h else None
def sw(p): return console.start_world(argparse.Namespace(load=str(p),until=None,replay_anyway=True,scenario=None))[0]
@pytest.mark.parametrize("texts",[(ORDER,),(ORDER,OTHER_WORDS),(ORDER,ORDER)],ids=["once","two words","the same twice"])
@pytest.mark.parametrize("later",[0,45])
def test_save(tmp_path,texts,later):
    u=Under(tmp_path); u.g.driver.tick(61); held(u,*texts); u.g.driver.tick(later) if later else None; w=u.g.world; s=u.g.driver.save("waiting"); p=Path(s.data["path"]); print("\n==",len(texts),"said,",later,"s run on | waiting",len(u.desk._stand_downs),inputs(w)); roads(w,"IN THE WAIT")
    for cp in (True,False):
        if not cp: [q.unlink() for q in p.parent.iterdir() if q!=p]
        v=sw(p); print("   loaded by",v.loaded_from,"| released",v.agents[OFFICER].agent.released,"| seat",list(director_seats(v)),"| told",told(v),"| log",[e.text[:60] for e in D.log_of(v).entries][-2:])
        v2=console.start_world.__globals__["replay_mod"]; roads(v,"loaded, saved at once")
    con=console.Console(Game(tmp_path).world,out=io.StringIO()); con.handle_line(f"replay {p}"); print("   the console's replay: told",told(con.world),"released",con.world.agents[OFFICER].agent.released)
@pytest.mark.parametrize("when",["the same second","a minute on"])
@pytest.mark.parametrize("who",["the seated director","the owner's prompt"])
def test_again(tmp_path,when,who):
    u=Under(tmp_path); u.g.driver.tick(61); held(u,ORDER); s=u.g.driver.save("waiting"); p=Path(s.data["path"]); v=sw(p); g=Game(tmp_path,world=v); v.consent_records_dir=None
    if when!="the same second": g.driver.tick(60)
    t=v.clock.tick
    if who.startswith("the seated"):
        h=v.agents["director"]; h.model=Fake([reply("",call("world_order",text=ORDER)),Reply()],loop=False,when_done=Reply())
        from freesail.agents import tools; r=tools.call(v,"director","world_order",{"text":ORDER}) if when=="the same second" else None
        if r is None: g.driver.tick(EVERY+5)
    else: r=D.direct(v,ORDER,by="the owner") if False else v.world_order(ORDER,"the owner").text
    print("\n==",who,"says it again",when,"| at",t,"| released",v.agents[OFFICER].agent.released,"|",str(r)[:120],inputs(v)); g.driver.tick(30); roads(v,"then")
