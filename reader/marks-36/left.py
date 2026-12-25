# ruff: noqa
"""Files written by an old build itself as a consort's captain leaves: python left.py <dir>. Its own saver is given the hull. 'a' and 'b' are two games from one beginning, alike
but for what the X's captain ordered aboard her; 'c' is a's game half a minute later; 'd' the same with our own officer leaving (the game at the top); 'e' in the captain's own turn."""
import sys, json, gzip
from pathlib import Path
from freesail.agents import Fake, Harness, SamplingPolicy, call
from freesail.agents.agent import captain, officer
from freesail.agents.model import Reply
from freesail.core import replay
from tests.test_between_hulls import _brig_alongside
d=Path(sys.argv[1]); d.mkdir(exist_ok=True)
def game(name,order,later=0,who="x",turn=False):
    w,_v,x=_brig_alongside(); us=w.first_hull
    p=d/f"{name}.json"; wrote=[]
    def save(world,reason): wrote.append(type(world).__name__); replay.save_to_file(world,p); return p
    todo=[order]
    def act(l,t):
        if "tool_results" in l: return Reply()
        if todo: return Reply(calls=(call("submit_order",text=todo.pop(0)),))
        return Reply(text="FREESAIL-OPT-OUT") if turn=="opt" else Reply(calls=(call("stand_down",reason="to rest"),)) if turn else Reply()
    P=SamplingPolicy.in_lockstep(30,"urgent"); o=Harness(us,officer(P,world=us),Fake([Reply()],loop=True),save=save if who=="us" else (lambda *_:None)); o.model_name,o.door="the fake","runner"; o.start()
    h=Harness(x,captain(P,world=x),Fake([act],loop=True),save=save if who=="x" else (lambda *_:None)); h.model_name,h.door="the fake","runner"; h.start(); w.run(60+later)
    if not turn: (h if who=="x" else o).door_act("stand_down","to rest","its own word")
    else:
        for _ in range(10):
            if h.agent.released: break
            w.run(30)
    print(name,"written of a",wrote,"tick",w.clock.tick,"our log",us.log.digest()[:8],"hers",x.log.digest()[:8],"her captain",h.agent.state,flush=True)
    with gzip.open(p.with_suffix(".checkpoint")) as f: print("   header",{k:(v if not isinstance(v,str) else v[:8]) for k,v in json.loads(f.readline()).items() if k in("seed","end_tick","journal_len","inputs_len","digest","save")},"save's",(lambda s:(s["seed"],s["end_tick"],len(s["journal"]),len(s.get("inputs") or [])))(json.loads(p.read_text())))
game("a","heave the lead"); game("b","heave the log"); game("c","heave the lead",30); game("d","heave the lead",0,"us")
