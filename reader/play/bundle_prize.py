"""An old save with a prize crew in her, opened here by the checkpoint and by the acts, and the hands then ordered about. bundle_prize.py FILE"""
import os,sys; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play")
from hands import *; from freesail.api.session import ship_factory
for road in ("checkpoint",replay.BY_ACTS):
    for seq in (["send the boat to the Fly with five hands","send the boat to the Fly for our hands","send the boat to the Fly for our hands"],["send the boat to the Fly for our hands"],["send the boat to the Fly for three hands"],["send the boat to the Fly for her hands"]):
        w=replay.load_report(sys.argv[1],ship_factory)[0] if road=="checkpoint" else replay.replay(replay.load_file(sys.argv[1]),ship_factory,road=road)
        print("==",road,seq[0]); s=Watch(w); t0=w.clock.tick; j=next(h for h in w.hulls.values() if h.ship.name=="Fly"); s.say("begin"); o(w,"the prize")
        for t in seq:
            o(w,t); s.run(3600,10); s.say("an hour on"); o(w,"the prize")
            with w.as_hull(j): print("      her list:",[x for x in w.submit("the people").text.split(". ") if "hands of" in x])
        print("      our list:",[x for x in w.submit("the people").text.split(". ") if "hands of" in x]); log(w,t0); sys.stdout.flush()
