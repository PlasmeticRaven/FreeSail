import os,sys; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play")
import prizein as Z
from hands import *; from freesail.api.session import ship_factory
S="/tmp/claude-0/s/268865888708/scratchpad/"
def men(w): return [x for x in w.submit("the people").text.split(". ") if "hands of" in x]
for f in sys.argv[1:]:
    for road in ("checkpoint",replay.BY_ACTS):
        try: w=replay.load_report(S+f,ship_factory)[0] if road=="checkpoint" else replay.replay(replay.load_file(S+f),ship_factory,road=road)
        except Exception as e: print("==",f,road,type(e).__name__,str(e)[:200]); continue
        if w.clock.tick<300: w.run(300)
        j=next(h for h in w.hulls.values() if h.ship.name in("Fly","Deux Frères")); nm=j.ship.name
        print("==",f,road,w.clock.tick,Z.books(w),"all",count(w)[1],"kept",{k:len(v) for h in w.hulls.values() for k,v in ((h.ship.extra or {}).get("prize_crews") or {}).items()}); o(w,"the prize")
        with w.as_hull(j): print("   her list:",w.submit("the people").text[-330:])
        for t in (f"send the boat to the {nm} for our hands",f"send the boat to the {nm} with ten hands",f"send the boat to the {nm} for our hands"):
            o(w,t); w.run(2700); print("     ",Z.books(w),"twice",len(count(w)[2]),"all",count(w)[1],"ours' list:",men(w),"|",w.submit("the prize").text[40:110])
