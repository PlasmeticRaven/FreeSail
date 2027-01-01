# ruff: noqa
"""The officer leaves by each way after another game is begun; his old game's log beside that of a twin who left alike and whose game goes on, word for word; the same for the station's state."""
import sys,tempfile
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
import test_kept_seat as KS
from test_mcp_server import frigate_world
OFF=KS.OFFICER
def play(out,replaced,orders):
    s=KS.Seated(Path(tempfile.mkdtemp())); w=s.g.driver.world
    for o in orders: w.submit(o)
    s.b.wait=0.0; s.b.serve("say",{"text":"Sir."}); s.b.serve("submit_order",{"text":"ask the captain may I set the royals?"}); w.submit("tell the officer Aye")
    KS.read_whole(s.b,s.b.serve("state",{}))
    if replaced: s.g.driver.replace_world(frigate_world(seed=11))
    a=w.agents[OFF].agent
    for _ in range(4):
        said=KS.read_whole(s.b,s.b.serve(*out))
        if a.released: break
    return [e.text for e in w.log],(a.has_deck,a.general,a.leaves_said(),a.released,a.released_reason,getattr(a,"held_over",None)),said
for orders in (["I have the deck"],["you may work the ship","you may tack ship"],["go below"]):
  for out in (("stand_down",{"note":"I go."}),("stand_down",{}),("opt_out",{"reason":"Enough."}),("opt_out",{"reason":"Enough.","final":True})):
    a,b=play(out,True,orders),play(out,False,orders)
    same=a[0]==b[0]; print(orders[-1],"|",out,"| log the same",same,"| state the same",a[1]==b[1],"|",a[1][:4])
    if not same:
        import difflib; print("\n".join(list(difflib.unified_diff(b[0],a[0],"twin","ended",lineterm="",n=0))[:10]))
    if a[1]!=b[1]: print("  ended",a[1],"\n  twin ",b[1])
