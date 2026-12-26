# ruff: noqa
"""A boat's first seconds, scene by scene: every ship's log line for line and where each lies, written to a file to be laid beside the other tree's. python first.py <out.json> [scene ...]"""
import sys, json, traceback
from tests import test_boat_command as C
from tests.test_crews import hove_to_world
out={}
def boat_hulls(w): return [h for h in w.hulls.values()]
def keep(name,w):
    out[name]={str(k):{"lines":[(e.tick,e.kind,e.text) for e in h.log],"at":[round(h.position.lat_deg,9),round(h.position.lon_deg,9)] if h.position else None} for k,h in w.hulls.items()}
    print(name,{k:len(v["lines"]) for k,v in out[name].items()},flush=True)
S={}
def scene(f): S[f.__name__]=f; return f
@scene
def player_prompt():
    w=hove_to_world(); w.run(60); print("  ",w.submit("go to the boat").text[:80])
    for o in("out oars","give way","steer north"): w.submit(o); w.run(7)
    w.run(300); return w
@scene
def tow():
    w=hove_to_world(); w.run(60); print("  ",w.submit("tow with the boat").text[:120]); w.run(600); return w
@scene
def standing():
    w=hove_to_world(); w.run(60); print("  ",w.submit('standing order "down": every glass then go to the boat').text[:120]); w.run(2400); return w
@scene
def standing_tow():
    w=hove_to_world(); w.run(60); print("  ",w.submit('standing order "tow": every glass then tow with the boat').text[:120]); w.run(2500); return w
@scene
def rules_ashore():
    from tests.test_visitor_ashore import at_falmouth
    w,x=at_falmouth(); print("  ",x.submit(f"send the boat ashore with {next(p.name for p in w.registry.persons() if p.home==x.id and p is not x.people.captain)}").text[:120]); w.run(5400); return w
@scene
def rules_to_us():
    w=C._made(); x=C.nancy(w); print("  ",x.submit("send the boat to the Amazon with the captain").text[:120]); w.run(2400); return w
@scene
def model():
    w=C._made(); C._voyage(w); return w
@scene
def player_seat():
    from freesail.agents.seat import seat_player
    w=hove_to_world(); w.run(60); s=seat_player(w,"officer",door="console"); print("  ",s.submit("go to the boat").text[:80])
    for o in("out oars","give way"): s.submit(o); w.run(7)
    w.run(300); return w
if __name__=="__main__":
    for n in sys.argv[2:] or S:
        try: keep(n,S[n]())
        except Exception as e: traceback.print_exc(limit=2); print(n,"FAILS",type(e).__name__,str(e)[:200])
    json.dump(out,open(sys.argv[1],"w"))
