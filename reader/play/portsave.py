"""A save with a captain coming in upon Brest (the frigate, wind W): made at 90 minutes; read by the three roads. argv: make|read file"""
import os,sys; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play")
import port as P, fight as F
from pathlib import Path
from freesail.core import replay; from freesail.api.session import ship_factory
def dig(w): return {h:(len(x.log),x.log.digest()[:12]) for h,x in w.hulls.items()}
def told(w): return {r.name:(r.next_due_tick-w.clock.tick)//60 for r in w.standing.book.rules if r.next_due_tick is not None}
f=Path(sys.argv[2])
if sys.argv[1]=="make":
    Path("reader/play/p-br-w.yaml").write_text(P.yaml("br-w")); w=F.begin("p-br-w"); w.run(5400); replay.save_to_file(w,f); Path(str(f)+".dig").write_text(repr(dig(w))); print("made",w.clock.tick,told(w)); w.run(3600); Path(str(f)+".on").write_text(repr(dig(w)))
else:
    d=eval(Path(str(f)+".dig").read_text()); on=eval(Path(str(f)+".on").read_text())
    for road in ("load",replay.BY_TRANSCRIPT,replay.BY_ACTS,"load, no checkpoint"):
        words=[]
        if road.startswith("load"):
            c=f.with_suffix(".checkpoint"); gone=road!="load"
            if gone: c.rename(str(c)+".x")
            try: w,r=replay.load_report(f,ship_factory); words=r.words
            finally:
                if gone: Path(str(c)+".x").rename(c)
        else: w=replay.replay(replay.load_file(f),ship_factory,road=road)
        print(road,"| at the save","same" if dig(w)==d else "PARTS","| glasses, minutes to run",told(w)); [print("     says:",x[:330]) for x in words]
        w.run(3600); print("     an hour on:","the maker's game" if dig(w)==on else "another game",[(e.tick,e.kind) for e in w.log if e.kind in("reckoning.fix","ship.aground","ship.anchored") and e.tick>5400])
