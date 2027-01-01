# ruff: noqa
"""A leaving for good: of one game? (a) said in good time, then another game; (b) said as another game is begun; (c) said as THE SAME GAME is opened again from its save (the page's load)."""
import sys,tempfile
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
import test_kept_seat as KS
from test_mcp_server import frigate_world
from freesail.core import replay
from freesail.api.session import ship_factory
def agents(w): return {n:("released" if h.agent.released else "HELD by "+str(h.model_name)[:20],[ (l.how,l.final) for l in h.agent.leavings]) for n,h in w.agents.items()}
def again(s):
    b=s.g.bridge(wait=0.0)
    try: t=KS.read_whole(b,b.serve("get_brief",{}))
    except Exception as x: t=repr(x)
    print("      another session of the same model:",b.phase,"|",t[:170].replace("\n"," "),"|",agents(s.g.driver.world))
for when in ("in good time, then another game","as another game is begun","as the same game is opened again","in good time, then the same game opened from a save before it"):
  for name,args in (("opt_out",{"reason":"Enough.","final":True}),("opt_out",{"reason":"Enough."}),("stand_down",{"note":"Going."})):
    s=KS.Seated(Path(tempfile.mkdtemp())); p=s.g.tmp/"x.json"; replay.save_to_file(s.g.driver.world,p); loaded=replay.load(p,ship_factory)[0] if "same game" in when else frigate_world(seed=11)
    if "in good time" in when: said=s.b.serve(name,args); s.g.driver.replace_world(loaded)
    else: s.g.driver.replace_world(loaded); said=s.b.serve(name,args)
    print("==",when,"|",name,args.get("final",""),"|",said[:110].replace("\n"," "),"\n      in the new game:",agents(s.g.driver.world)); again(s)
