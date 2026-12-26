# A prize is one ship with one company (package 151, H3), read at 15e2cee1

The delta 1bd2fb1c..15e2cee1, the code's side. Python 3.11, Linux. Before is 1bd2fb1c.

**NOT YET by 15e2cee1: one must, small, with a mend that I tried. The main thing is done well: the prize has one company, seen the same from both decks at the taking, and she costs no more to run.**

## The must

**Once more hands are sent to one's own prize, the two decks count her crew differently again.** OBSERVED in `tender`: a brig hove to close by, struck to the Amazon (put there and struck by the harness's orders), eight hands put aboard. Then `transfer Mr Russell and six hands to the Lise`, the order this hash opens to the player ("not yours to man" before). It is carried out. After it:
- our deck, `the prize`: "under Mr Ward with a prize crew of EIGHT and 16 prisoners";
- hers, `the prize crew`: "a prize crew of 15 of the Amazon's, 15 fit". Fifteen is true.
It is standard case 5, and it is what the hash is for: her count is kept in two places, the record's `crew`, written at the taking, and her muster.
MEND, TRIED on a copy: `the prize` counts her muster where she has a hull (`api/prize_readings.py`, `_prizes`; the code is below). Both decks say 15. The row's own `crew` in the same reading, and the director's truth (`api/readings.py`, `_truth_prize`), read the record too and want the same.
**The same cause, older, and it would be well mended with it:** the PRISONERS. After `take six of the prisoners aboard`, our deck still says "16 prisoners" of her, and hers "ten, six more taken out of her". It was so at 1bd2fb1c, so it does not hold the hash.

## The five things asked

**1. One record of her company?** At the taking, yes: her muster, her people and her prisoners are in her hull, and the counts on the record are taken from them. In `prize-home`, before and now:

| | 1bd2fb1c | 15e2cee1 |
|---|---|---|
| `where is Mr Ward`, ours | "on the quarterdeck" (ours) | "prize master of the Deux Frères, aboard her" |
| in command, hers | Mr Winslow, her old master | Mr Ward |
| `the prisoners`, hers | none | 16, by name where they have one |
| `the prize crew`, hers | 16 "of the Amazon's", her own men | eight |

Three prizes struck one after another have three prize masters (Mr Ward, Mr Morris, Mr Jarvis); before, Mr Ward had all three.
What still reads the old way: `burn` reads the old store, for an older save alone. The far action takes its losses from the record's counts (`prizes.py`, about 1698; read, not played). One known truth's test (7.624) still loops over `prize_crews`, which is always empty now; its next loop, over the hulls, covers it.

**2. An older checkpoint.** `prize-home` saved at 1bd2fb1c with a prize manned on the record, opened here: it loads by its checkpoint, she stays as she was in every answer I asked, and an hour runs on. Burnt there, or retaken, by the game's own functions: no error, and Mr Ward is ours. Burning adds sixteen to our muster where eight are due (272 for 264), as it did at 1bd2fb1c: an edge.

**3. The cost.** Three far prizes in `encounter`, both hashes run side by side: ten hours of play took 570 seconds before and 596 now. Asleep and far they cost nothing I can see; awake near us each costs what any crewed ship does, as before, when they were woken too. The taking itself takes about 0.9 of a second, 0.6 before. I stopped at ten hours of the day asked for, for time.

**4. The refusals.** "No hands can be spared for a prize crew this minute: every fit seaman is at work. The merchant brig lies struck; give the order again when the work in hand is done, or belay it.": true, nothing is taken, and the same order serves when the hands are free. Before: "Mr Ward and 0 hands". A prize too far, or under way, is refused in the boat's own true words. A consort is still refused by the Admiralty's rule.

**5. Plants, by file.** `prizes.py`: no hull made at the taking, CAUGHT (case 5); the hull left awake as made, not caught. `people.py`: "in command" said of the prisoner, CAUGHT (case 5); a man of another ship in our boat found by nobody, not caught. `orders/prize.py`: a crew of nobody sent, CAUGHT (case 11). `transfer.py`: one's own prize not excepted, CAUGHT (case 5); the exception given to everybody, CAUGHT (three tests of `test_company_moved`).

## Edges, a line each

- An officer sent to the prize who is not her master is "Nobody aboard answers to 'Mr Russell'" from our deck; her master is found. By case 5 he is hers and gone from us; the player may still wonder.
- A prize's `the ship` says "a merchantman of France" with our colours over her; so it was for a prize taken close aboard.
- She keeps our company about as well as before in eight hours of `prize-home`, and in neither had she come into port when we had.

## What ran

`test_prizes`, `test_prize_scenarios`, `test_prize_court`, `test_court`, `test_company_moved`, `test_standard_cases_people`, slow tests with them: 125 passed.

## Not checked

The join J3; Windows; the page; a seated captain put into a prize; a whole day's run; the replay of an older save with a far taking in it.

## The probes and the mend

```python
import sys
exec(open(__file__.replace("pq3","pp4")).read().split("sc, *steps")[0])
from freesail.world import prizes as P
def look(w):
    for v in ("Deux Frères",): 
        r = P.record_of(w.vessels.find(v)) or {}; print("   rec", {k: r.get(k) for k in ("crew","prisoners","master","manned","fate")}, "ours", len(w.ship.extra["crew"].sailors), "Ward", [(p.home, p.hull, p.where) for p in w.registry.persons() if p.name == "Mr Ward"], "pc", list((w.ship.extra.get("prize_crews") or {})))
def q(w, s): print("Q>", s, "|", w.submit(s).text[:420])
def game(sc): return prepare_game(server_parser().parse_args(["--scenario", f"data/scenarios/{sc}.yaml"]), say=lambda _l: None)
from freesail.core import replay; from freesail.api.session import ship_factory
print("### burn / refuse, a new prize"); w = game("prize-home"); w.run(400); look(w); q(w, "transfer Mr Russell and six hands to the Deux Frères"); q(w, "heave to"); w.run(900); q(w, "what is in sight"); q(w, "transfer Mr Russell and six hands to the Deux Frères"); w.run(2400); look(w); q(w, "the prize"); q(w, "where is Mr Russell"); q(w, "the people")
with w.as_hull(w.vessels.find("Deux Frères").crew): q(w, "the people"); q(w, "the prize crew")
q(w, "take the prisoners aboard"); w.run(1500); q(w, "the prisoners"); q(w, "burn the Deux Frères"); w.run(1500); look(w); q(w, "where is Mr Ward")
if len(sys.argv) > 1:
    print("### an older checkpoint, burnt"); w, r = replay.load_report(sys.argv[1], ship_factory); look(w); print(P.burn.__name__ if hasattr(P,"burn") else [x for x in dir(P) if "burn" in x or "destroy" in x]); q(w, "heave to"); w.run(900); q(w, "burn the Deux Frères"); w.run(1500); look(w); q(w, "where is Mr Ward")
print("### retaken"); w = game("prize-home"); w.run(400); print(w.world_order('ship: a privateer brig "Vengeur" of France at 49.5 N 6.0 W, bound for Brest').text[:150]); print(w.world_order('ship "Deux Frères": struck to the Vengeur').text[:300]); w.run(60); look(w); q(w, "where is Mr Ward"); print([x for x in w.people.describe() if "Ward" in x]); q(w, "the prize")
with w.as_hull(w.vessels.find("Deux Frères").crew): q(w, "the people")
```

```python
exec(open(__file__.replace("pq7","pq3")).read().replace('"pq3"','"pq7"').split('print("### burn')[0])
w = game("tender"); w.run(300); p = w.position
print(w.world_order(f'ship: a merchant brig "Lise" of France at {p.lat_deg+.004:.4f} N {abs(p.lon_deg):.4f} W, bound for Brest').text[:120]); print(w.world_order('ship "Lise": order heave to for a watch').text[:120]); w.run(240)
v = w.vessels.find("Lise"); print("speed", v.speed_kn); print(w.world_order('ship "Lise": struck to the Amazon').text[:200]); r = lambda: {k: P.record_of(v).get(k) for k in ("crew","prisoners","master")}
o = "transfer Mr Russell and six hands to the Lise"; q(w, o)
for i in range(40):
    w.run(60)
    if w.people.find("Mr Russell") is None or i > 35: break
print(i, r(), "speed", v.speed_kn, len(v.crew.ship.extra["crew"].sailors)); q(w, "where is Mr Russell"); q(w, "the prize"); print([x for x in w.people.describe() if "prize" in x or "Russell" in x])
with w.as_hull(v.crew): q(w, "the people"); q(w, "the prize crew")
q(w, "transfer Mr Pascoe and two hands to the Raven")
w.run(1500); q(w, "take six of the prisoners aboard"); w.run(2400); q(w, "the prisoners"); q(w, "the prize"); print(r())
with w.as_hull(v.crew): q(w, "the prisoners"); q(w, "the prize crew")
print([e.text[:200] for e in w.log.all() if "prison" in e.text.lower() or "landed" in e.text.lower()][-8:])
```

```python
import sys, time, resource
exec(open(__file__.replace("pq2","pp4")).read().split("sc, *steps")[0])
from freesail.world import prizes as P
n, hours, off = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])
w = prepare_game(server_parser().parse_args(["--scenario", "data/scenarios/encounter.yaml"]), say=lambda _l: None); w.run(60); p = w.position
for i in range(n):
    e = w.world_order(f'ship: a merchant brig "Prize{i}" of France at {p.lat_deg - off*(1+.15*i):.4f} N {abs(p.lon_deg)+.03*i:.4f} W, bound for Brest'); print(e.text[:160])
w.run(5)
for i in range(n):
    t = time.time(); e = w.world_order(f'ship "Prize{i}": struck to the Amazon'); print(round(time.time()-t, 2), "s to take;", e.text[:200])
hs = lambda: [(v.name, v.crew is not None and (v.crew.awake, sum(1 for _ in v.crew.log.all())), v.detail, (P.record_of(v) or {}).get("crew"), (P.record_of(v) or {}).get("prisoners"), (P.record_of(v) or {}).get("master")) for v in [w.vessels.find(f"Prize{i}") for i in range(n)] if v is not None]
print(hs()); t0 = time.time()
for h in range(int(hours*2)):
    w.run(1800); print(f"{(h+1)/2} h", round(time.time()-t0, 1), "s", [(a[0], a[1], a[2]) for a in hs()], flush=True)
from freesail.core import replay
import os
replay.save_to_file(w, sys.argv[4]); print("save", os.path.getsize(sys.argv[4]), "checkpoint", os.path.getsize(str(replay.checkpoint_path(__import__("pathlib").Path(sys.argv[4])))), "rss MB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024)
print("log tail", [e.text[:120] for e in w.log.all()][-5:])
```

(`pp4` is the start of a script that plays orders at a scenario: `prepare_game(server_parser().parse_args(["--scenario", ...]))`.)

```python
import re
p='freesail/api/prize_readings.py'; s=open(p).read(); a="int(rec.get('crew', 0))"; assert s.count(a)==1
s=s.replace(a,"_crew_now(v, rec)"); s+='''

def _crew_now(vessel, rec):
    """Her prize crew as her own muster has it, where she has a hull; the record's count for one with none."""
    crew = getattr(getattr(getattr(vessel, "crew", None), "ship", None), "extra", {}).get("crew")
    return len(crew.sailors) if crew is not None and rec.get("master_home") else int(rec.get("crew", 0))
'''
open(p,'w').write(s)
```
