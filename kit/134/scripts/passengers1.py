"""Faults 174 and 178 on the trunk's code: persons found by an id their words do not carry."""
import sys, os
sys.path.insert(0, os.getcwd())
from freesail.world.movement import by_waterman
from tests.test_orders_places import in_falmouth
def show(w, p, head): print(f"  {head}: aboard={p.aboard} where={p.where!r} port={p.port!r}")
def people(w): return [(p.id, p.name, p.role) for p in w.people.all][:12]
print("== 178: a scenario's passenger with an id of its own, sent ashore by the boat")
w = in_falmouth(people=[{"id": "author_robert_dawley", "name": "Robert Dawley", "role": "passenger", "place": "cabin"}])
d = w.people.find("Robert Dawley"); print("  id", d.id, "| found by id:", w.people.find(d.id))
e = w.submit("send the boat ashore with Robert Dawley"); print(" ", e.kind, e.text[:110])
for k in range(120):
    w.run(60)
    if not w.dealings.boat.away: break
show(w, d, f"boat back after {k+1} min"); print("  ", [x.text for x in w.log if x.kind.startswith("boat.") ][-4:])
from freesail.orders.errors import OrderError
from freesail.world import movement as M
w.run(3*3600); show(w, d, "three hours on")
print("== 174: persons who hire a waterman, by who they are")
w = in_falmouth(people=[{"id": "author_robert_dawley", "name": "Robert Dawley", "role": "passenger", "place": "cabin"}])
r = w.world_order('person: make "Jenkins", a broker, ashore at Falmouth', "the test"); print(" ", r.text[:120])
for who in ("the captain", "the mate", "Robert Dawley", "Jenkins"):
    p = w.people.find(who)
    if p.where != "shore" and p.aboard is False: print("  ", who, "skipped", p.where)
    try: k, t, data = by_waterman(w, p)
    except OrderError as x: print("  ", who, "REFUSED", x); continue
    w.run(data["due_tick"] - w.clock.tick + 120)
    print(f"   {who:15} id={p.id!r:28} to {data['to']:5} -> aboard={p.aboard} where={p.where!r}")
