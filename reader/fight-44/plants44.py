# ruff: noqa
"""Does the re-pinned test still catch? python plants44.py (in a copy of the tree)"""
import subprocess, sys
B="freesail/combat/boarding.py"; H="freesail/combat/hits.py"; plants={
 "the followed ship's side lost, as before carried fault 142":(B,"    hull = hulls.get(ship_id)\n","    hull = hulls.get(ship_id) if ship_id != getattr(world_of(world), 'followed', None) or ship_id == 'the ship' else None\n"),
 "a loss in the fight counted twice over for her":(B,"f.lost_defence += ","f.lost_defence += 1 * "),
 "the lot drawn on the gunnery's stream":(H,"        return world.rng.stream(LOT_STREAM)\n","        return world.rng.stream('gunnery')\n"),
 "the lot's stream new at every hit":(H,"        return world.rng.stream(LOT_STREAM)\n","        return random.Random(7)\n"),
}
for n,(p,a,b) in plants.items():
    s=open(p).read()
    if s.count(a)<1: print("==",n,"no such line"); continue
    open(p,"w").write(s.replace(a,b)); r=subprocess.run([sys.executable,"-m","pytest","-q","--slow","-n","2","-p","no:cacheprovider","--tb=line","tests/test_boarding_checkpoint.py"],capture_output=True,text=True).stdout
    print("==",n); print("\n".join(l[:200] for l in r.splitlines() if l.startswith(("FAILED","E  "))) or "   NOT CAUGHT",flush=True); open(p,"w").write(s)
