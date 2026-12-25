"""str24b's day with every intent given to a prize written down: OUT SCEN HOURS plain"""
import sys, os, json
sys.path.insert(0, os.getcwd())
import freesail.world.prizes as P
sys.path.insert(0, "/scratch")
import reach330 as R
G = []; O = P._give_intent; OP = P.possess
def give(world, vessel, words, role):
    had = getattr(vessel, "brain", None) is not None
    r = O(world, vessel, words, role); b = getattr(vessel, "brain", None)
    G.append([int(P._root(world).clock.tick), vessel.name, words, role, "had a captain" if had else ("the player's" if b is None else "NO CAPTAIN"), None if b is None or b.intent is None else b.intent.kind]); return r
P._give_intent = give
src = open("/scratch/str24b.py").read()
exec(compile(src, "str24b.py", "exec"))
d = json.load(open(sys.argv[1])); d["given"] = G; d["reach330"] = R.table(); json.dump(d, open(sys.argv[1], "w")); print("GIVEN", sys.argv[2], json.dumps(G, ensure_ascii=False), flush=True); print("REACH", sys.argv[2], json.dumps(R.table(), ensure_ascii=False), flush=True)
