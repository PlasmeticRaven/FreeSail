"""V60: a player's game saved while a ship far off is followed, opened by both roads, the player's own ship followed again, run on. near|far from a tree's root."""
import sys,json,shutil,tempfile; from pathlib import Path
T=Path(tempfile.mkdtemp()); from freesail.core import replay; from freesail.api.session import ship_factory
from freesail.world.geo import Position
src=open(__file__.rsplit("/",1)[0]+"/pf.py").read(); far=sys.argv[1]=="far"; exec(src.split("def wind")[0].split("import sys, json",1)[1])
at="45 00 N 19 00 W" if far else "49 30 N 5 40 W"
w.world_order(f'ship: a merchant brig "Far" of Britain at {at}, bound for Falmouth, intent: bound for Falmouth','the owner'); w.run(600); w.follow("Far"); w.run(300)
replay.save_to_file(w,T/"s.json"); j=T/"j"; j.mkdir(); shutil.copy(T/"s.json",j); d0=w.log.digest()
def sy(w): return [(s.kind,round(s.x_km,3),round(s.y_km,3)) for s in w.systems.systems]
def on(x): x.run(120); x.follow("the ship"); x.run(1800); return sy(x),x.log.digest(),round(x.wind.direction_from*57.3),round(x.wind.speed*1.944)
L=[(k,)+replay.load_report(g,ship_factory) for k,g in (("checkpoint",T/"s.json"),("journal",j/"s.json"))]; a=on(w); print("played on",a[2:],len(a[0]),"systems")
for k,x,r in L:
    try: b=on(x); print("  ",k,r.how,"the same:",b==a,b[2:],len(b[0]),[y[:150] for y in r.words],flush=True)
    except Exception as e: print("  ",k,type(e).__name__,str(e)[:100],"tick",x.clock.tick,flush=True)
