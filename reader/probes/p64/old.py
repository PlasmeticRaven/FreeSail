"""V63: make DIR on the parent / open DIR on the hash: a game saved with the player's boat out in a heavy sea that never took her there."""
import sys; sys.path.insert(0,__file__.rsplit("/",1)[0]); from caught import *
m,d=sys.argv[1:3]; os.makedirs(d,exist_ok=True)
if m=="make":
    w=make("cutter",30.0); w.run(5); say(w,"go to the boat",60); w.run(3600); print(w.own.ship.name,sea_of(w).state); replay.save_to_file(w,d+"/s.json"); j=d+"/j"; os.makedirs(j); shutil.copy(d+"/s.json",j)
else:
    for p in (d+"/s.json",d+"/j/s.json"):
        g,r=replay.load_report(p,ship_factory); print(r.how,g.clock.tick,g.own.ship.name,[x[:200] for x in r.words]); g.run(1300); print("  ",g.own.ship.name,sea(g.first_hull.log if hasattr(g,"first_hull") else g.__dict__["_own"].log))
