"""Every road by which a far ship leaves a set, on whichever tree is run in."""
import sys, math
sys.path[:0] = [".", "tests"]
from tests.test_squadrons import convoy_world
from freesail.world import signals as S, squadrons as Q
from freesail.world.geo import bearing_and_distance
def ordered(w, order):
    e = w.world_order(order, "the test"); assert e.data["result"] == "done", e.text
def hoist(w, frm, words, book="numerary", to=None):
    books = S.books_for_nation(w.nations, "britain")
    entry, q = books.find(words, book)
    return S.make_hoist(S.vessel_locker(frm), books, entry, q, frm.id, int(w.clock.tick), to=to or "")
def show(w, tag, v, d0=None):
    print(f"  {tag:14s} in sea {v in w.vessels.vessels} done {v.done} state {v.state!r} brain {getattr(v.brain,'state',None)!r} plan {[l[2] if l[0]=='to' else l[:2] for l in v.plan]} run {v.distance_run_m/1852:.1f} nm")
roads = sys.argv[1:] or ["order","dissolved","nobody","part company","disperse","join","no goal","commander","leader gone","nothing"]
for road in roads:
    w, sq, harpy = convoy_world(); w.run(180)
    a, b = w.vessels.get(sq.members[1]), w.vessels.get(sq.members[2])
    c = w.vessels.get(sq.members[3])
    print("==", road)
    who = [a, b]
    if road == "order":
        for v in who: ordered(w, f'squadron "the convoy": detach {v.name}')
    elif road == "dissolved": ordered(w, 'squadron "the convoy": dissolve')
    elif road == "nobody":
        for v in who: ordered(w, f'ship "{v.name}": under the orders of nobody')
    elif road == "part company":
        for v in who: hoist(w, harpy, "part company", to=v.id)
    elif road == "disperse": hoist(w, harpy, "the convoy to disperse", "convoy")
    elif road == "join":
        ordered(w, "squadron: \"the second\" of britain under M4 with M3, bound for the Start"); w.run(120)
        for v in who: ordered(w, f'squadron "the second": join {v.name}')
    elif road == "no goal":
        sq.goal = ""
        for v in who: sq._lost(w, v.id)
    elif road == "commander":
        ordered(w, f'squadron "the convoy": commander {a.name}'); who = [a, harpy, b]
    elif road == "commander2":
        ordered(w, f'squadron "the convoy": commander {b.name}'); who = [b, harpy, a]
    elif road == "leader gone":
        w.vessels.vessels.remove(harpy); harpy.done = True; who = [a, b]
    elif road == "nothing":
        b.goal = ""; ordered(w, f'squadron "the convoy": detach {b.name}'); who = [b]
    for v in who: show(w, v.name + " at once", v)
    for n in (1, 59, 540, 3000):
        w.run(n)
    for v in who: show(w, v.name + " 1 h on", v)
