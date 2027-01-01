"""V59: courses given as a captain gives them. `cap.py GROUP` (road|sea|ships|hove) from a tree's root: where each ends, and what the log says of it."""
import sys; sys.path[:0]=[__file__.rsplit("/",1)[0],__file__.rsplit("/",1)[0]+"/../p56"]
from kin import *
from tests.test_ports import world_at
SAY=("belayed","not wanted","come round","boxed off","gathered way","given her","Could not","Missed","hove to","aback","later order")
def sea(h=285.,u=4.,ship=None,settle=600):
    kw={"ship":ship} if ship else {}
    w=world_at({"lat_deg":49.6,"lon_deg":-5.4},heading=h,wind=0.0,speed=u,**kw); w.submit("set plain sail"); w.run(settle); return w
def play(w,seq,after=1500,show=True):
    n=len(w.log); said=[]
    for o,dt in seq:
        e=w.submit(o); said.append((o,dt,e.kind.split(".")[-1],e.text)); w.run(dt)
    w.run(after); s=state(w)
    ev=[(e.tick,e.text[:170]) for e in list(w.log)[n:] if any(k in e.text for k in SAY) and e.kind not in("order.accepted",) or e.kind in("ship.wore","ship.tacked","ship.aground","work.belayed","helm.course_given")]
    return s,ev,said
def tell(tag,w,seq,**k):
    try: s,ev,said=play(w,seq,**k)
    except Exception as e: print("##",tag,"RAISED",type(e).__name__,str(e)[:200],flush=True); return
    print(f"## {tag} | {'; '.join(f'{o} (+{d}s)' for o,d in seq)}\n   ENDS {s['helm']} target {s['target']} head {s['head']} {s['tack']} {s['u']} kn queue {s['queue']} {s['extra']} {'AGROUND' if events(w,'ship.aground') else ''}")
    for o,d,k2,t in said: print("   >",o,"|",t[:200])
    for x in dict.fromkeys(ev): print("     ",*x)
    sys.stdout.flush()
G=sys.argv[1]
if G=="road":
    for q in (["steer SW","steer SE by S"],["steer SE by S","steer SSE"],["steer SE by S","steer E"],["wear ship","steer SE by S"],["steer SE by S","steer SW","steer SE by S"],["steer SE by S","steer SW","steer SE by S","steer SW","steer SE by S","steer SW"],["steer SE by S","keep her full and by"],["steer SE by S","heave to","steer SSE"],["steer SE by S","wear ship"]): tell("road",scene(),[(o,60) for o in q],after=900)
if G=="sea":
    L=[["steer SE by S",45,"steer W by N",30,"steer SSE",0],["steer SE by S",45,"steer W by N",30,"heave to",0],["steer SE by S",45,"steer W by N",30,"keep her full and by",0],["steer SE by S",45,"steer W by N",30,"steady",0],["steer SE by S",45,"steer W by N",30,"steer SE by S",0],["steer SE by S",45,"steer W by N",30,"wear ship",0],
       ["steer SE by S",45,"steer W by N",30,"bear away two points",0],["steer SE by S",45,"steer W by N",30,"let go the anchor",0],["steer SE by S",45,"steer W by N",30,"shape a course for the lizard",0],["steer SE by S",45,"steer W by N",30,"steer S",30,"steer W",0],["steer ENE",45,"steer W by N",20,"steer E",0],["steer ENE",45,"heave to",30,"steer W by N",0],["tack ship",45,"steer W by N",0],["wear ship",45,"steer W by N",0],["wear ship",45,"steer SE by S",0]]
    for q in L: tell("sea",sea(),list(zip(q[::2],q[1::2])))
if G=="ships":
    for sh in ("lugger","tartane","xebec","cutter","brig"):
        for q in (["steer SE by S",45,"steer W by N",0],["steer ENE",45,"steer W by N",0],["heave the log",1,"steer SE by S",30,"steer SSE",0],["steer ENE",120,"steer E",0]): tell(sh,sea(ship=f"data/ships/{sh}.yaml"),list(zip(q[::2],q[1::2])),after=1800)
