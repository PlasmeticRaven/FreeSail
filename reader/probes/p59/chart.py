"""V60: an observed world saved while a ship is followed, opened, `follow nobody`, run on. near: a ship 40 miles off and not 1,100 km. From a tree's root."""
import sys; sys.path.insert(0,__file__.rsplit("/",1)[0])
exec(open(__file__.rsplit("/",1)[0]+"/follow.py").read().split("for how in")[0])
import freesail.core.world as W
for name in ("Aa","Bb"):
    w=make(); w.run(600); w.world_order("ship \"Aa\": intent patrolling off the Wolf within 4 miles"); print(name,"chart before",w.first_hull.chart is not None if hasattr(w,"first_hull") else "?"); w.follow(name); w.run(300); d=T/name; d.mkdir(); j=d/"j"; j.mkdir(); replay.save_to_file(w,d/"s.json"); shutil.copy(d/"s.json",j)
    for k,g in (("played on",None),("checkpoint",d/"s.json"),("journal",j/"s.json")):
        x=w if g is None else replay.load_report(g,ship_factory)[0]
        try: x.run(300); x.follow("nobody"); x.run(600); print("  ",name,k,"runs on; chart",x.chart is not None,len(x.log))
        except Exception as e: print("  ",name,k,type(e).__name__,str(e)[:100],"tick",x.clock.tick)
