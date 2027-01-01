# Verdict 55: package 154, step 1 (ed7b14a29, the sight's one rule)

**PASS. No must. One should, on the guard of the test; one edge.** The three old sums are one rule now,
and I found no answer changed.

Read: ed7b14a29db95845560d4e87d6a435f2f28ba52a against its base 950c69544. Python 3.11. My lens: the
code.

## 1. One rule now (READ)

- The three old copies are gone: `Vessels.strangers_of`, `Vessels.in_sight` and `orders._horizon` all
  ask `freesail/world/sight.py` (`reach_nm`, `sees`). In `freesail/` the step changes only `orders.py`,
  `ships.py` and `sight.py`.
- The four places the report leaves are untouched: nothing in `freesail/combat` or `freesail/api` is in
  the diff.
- **A fourth copy: none found.** What looks like one answers another question: `marks.seen_range_nm` (a
  cask), `action._witnessed` (eight miles by day, one by night), `lookout.glass_tier` (the glass),
  `lookout._shore_limit` and the same in `brains.py` (the land), `signals.light_now`, `chart.py` (marks
  and lights), `sea.horizon_nm` (one eye's own) and `viewer_coast.py` (the coast view).

## 2. No answer changed (OBSERVED)

- 1,000 random scenes of 40 ships on both trees: four hours of day and night, visibility from none
  given to fog to without limit, boats' limits, heights of ships, eyes from 0 to 30 m. The far answers,
  the near sightings (10,293 sails, 2,127 lights, 2,161 sounds in fog) and the order's horizon are the
  same to the last figure.
- Four scenarios run on both trees give the same digest: the encounter 5 h, the
  squadron 2 h, the first passage 6 h, the convoy 3 h.
- Tests, slow in, none failed:
  - sight, lookout, strangers, orders and their neighbours, ten files: 256 passed, 2 skipped;
  - `test_captain_trials.py` (the pinned days) and `test_squadrons.py`: 29 passed.

**EDGE:** with a visibility that is not a number, `in_sight` saw nobody and now sees all. By reading,
the weather never gives one.

## 3. The guard against a second copy

Planted in the game, with `tests/test_sight.py` run on each:

| Planted | Seen |
|---|---|
| a second copy by `horizon_nm(...)`, and by `geo.horizon_nm(...)` | red, both |
| the night, the weather or a boat's limit forgotten in the rule | red, all three |
| the edge off by 0.05 of a mile; the doubt by another height | red, both |
| a copy by `import horizon_nm as far` | **green** |
| a copy by the constant `HORIZON_NM_PER_ROOT_METRE` | **green** |
| a looker asking `reach_nm` as by day, with the night's mile kept beside it | **green** |

**SHOULD:** let the guard also refuse the two *names* outside the files allowed them: an import of
`horizon_nm` under any name, and `HORIZON_NM_PER_ROOT_METRE`. That closes the first two. The third is
harder to guard and I would leave it. None of the three is in the tree, so nothing waits on this.

## 4. The guards that walk the whole tree

I did not find your list of seventeen written out in the documents, so I chose my own: every test that
walks the tree by `rglob`. Seven files whole (`test_hull_form`, `test_one_arithmetic`, `test_profile`,
`test_token_doors`, `test_windows_tests`, `test_in_world`, `test_conftest_lists`) and six single tests
of `test_replay`, `test_lateen_whole`, `test_knowledge`, `test_driver` and `test_range_audit`: **482
passed**. If your list has others, name them and I run those.

## Not checked

`test_replay`, `test_lateen_whole`, `test_knowledge`, `test_driver` and `test_range_audit` whole: a run
of them with others met my time limit at 47% with nothing red. The step merged with today's trunk.
Windows. Speed. No agent program, model or outside service was started.

## Probes

The random scenes, run on each tree and the digests compared:

```python
import random, math, hashlib, sys, json
from types import SimpleNamespace as NS
import importlib.util, os
p = os.environ["TREE"] + "/tests/test_sight.py"; src = open("<scratch>/h/tests/test_sight.py").read().replace("from freesail.world import orders, sight", "from freesail.world import orders")
ns = {"__file__": p, "__name__": "x"}; exec(compile(src, p, "exec"), ns); W, put, S, orders = ns["_world"], ns["_put"], ns["S"], ns["orders"]
from freesail.world.geo import destination, bearing_and_distance; from freesail import units
S.Vessel.height_m = property(lambda s: s.__dict__.get("_hm", 16.0)); R = random.Random(7); from freesail.world.signals import vessel_locker; h = hashlib.sha256(); n = {"far": 0, "near": 0, "light": 0, "sound": 0, "all": 0}
for hour in (10, 23, 4, 21):
    w = W(hour); sh = [put(w, f"S{i}", ns["OPEN_WATER"]) for i in range(40)]; print(hour, w.daylight)
    for k in range(250):
        vis = R.choice([None, .2, .5, .99, 1.0, 1.5, 2.0, 4.0, 7.3, 15.0, 99.0, math.inf]); w.conditions = None if vis is None else NS(visibility_nm=vis, visibility="x")
        for s in sh:
            s.seen_within_nm = R.choice([None, None, None, .8, 2.0]); s.__dict__["_hm"] = R.choice([2.0, 9.0, 16.0, 30.0, 44.0]); s.position = destination(ns["OPEN_WATER"], R.uniform(0, 360), R.choice([R.uniform(0, 3), R.uniform(.9, 1.1), R.uniform(1.9, 2.1), R.uniform(0, 30)]) * units.NAUTICAL_MILE); s.anchored = R.random() < .3 if hasattr(s, "anchored") else None
        for s in sh:
            l = vessel_locker(s); l.fog_signals = R.random() < .6; l.lights = R.choice(['none', 'a light']); s.under_orders_of = R.choice(["", "x"])
        a = sh[0]; a.position = ns["OPEN_WATER"]; eye = R.choice([a.eye_m, 1.8, 30.0, 0.0])
        day = R.choice([w.daylight, "day", "night", "twilight", ""])
        try: far = [(x["id"], repr(x)) for x in w.vessels.strangers_of(w, a, set())]
        except Exception as e: far = repr(e)
        try: near = [(x.feature.modern, x.seen_as, x.bearing_deg if hasattr(x, "bearing_deg") else 0, x.distance_m if hasattr(x, "distance_m") else 0) for x in w.vessels.in_sight(a.position, eye, vis, day, viewer=a)]
        except Exception as e: near = repr(e)
        try: hz = repr(orders._horizon(w))
        except Exception as e: hz = repr(e)
        n["all"] += 1; n["far"] += len(far); n["near"] += sum(x[1] == "sail" for x in near) if isinstance(near, list) else 0; n["light"] += sum(x[1] == "light" for x in near) if isinstance(near, list) else 10**6; n["sound"] += sum(x[1] == "sound" for x in near) if isinstance(near, list) else 0
        h.update(repr((far, near, hz)).encode()); last = (str(far)[:120], str(near)[:120], hz)
print(n, h.hexdigest()); print(last)
for v in (float("nan"),):
    w.conditions = NS(visibility_nm=v, visibility="x"); print("nan visibility: far", len(w.vessels.strangers_of(w, sh[0], set())), "near", len(w.vessels.in_sight(sh[0].position, 20.0, v, "day", viewer=sh[0])))
```

The plants:

```python
import subprocess, shutil, re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
S=Path("<scratch>"); V="freesail/world/ships.py"; G="freesail/world/sight.py"; A="freesail/combat/action.py"; O="freesail/world/orders.py"
LOOK=(V,"            seen = sees(height_of_eye_m, v.height_m, nm, vis_nm, daylight, v.seen_within_nm)\n")
P={"a second copy, the old words":[(V,"from freesail.world.geo import Position, bearing_and_distance\n","from freesail.world.geo import Position, bearing_and_distance, horizon_nm\n"),(*LOOK,LOOK[1]+"            limit = min(vis_nm, horizon_nm(height_of_eye_m, v.height_m))\n            seen = BEYOND if nm > limit else 'whole'\n")],
"the same by geo.horizon_nm(...)":[(*LOOK,LOOK[1]+"            from freesail.world import geo\n            limit = min(vis_nm, geo.horizon_nm(height_of_eye_m, v.height_m))\n")],
"a copy under another name (import ... as)":[(*LOOK,LOOK[1]+"            from freesail.world.geo import horizon_nm as far\n            limit = min(vis_nm, far(height_of_eye_m, v.height_m))\n")],
"a copy by the constant":[(*LOOK,LOOK[1]+"            from freesail.world.geo import HORIZON_NM_PER_ROOT_METRE as k\n            limit = min(vis_nm, k * (math.sqrt(height_of_eye_m) + math.sqrt(v.height_m)))\n")],
"reach_nm asked in a looker with the mile kept beside it":[(*LOOK,"            from freesail.world.sight import reach_nm\n            limit = reach_nm(height_of_eye_m, v.height_m, vis_nm, 'day', v.seen_within_nm)\n            if daylight != 'day':\n                limit = min(limit, 1.0)\n            seen = BEYOND if nm > limit else 'whole'\n")],
"the night forgotten in the rule":[(G,'    if daylight != "day":','    if False:')],
"the weather forgotten":[(G,"    if visibility_nm is not None:","    if False:")],
"a boat's limit forgotten":[(G,"    if within_nm is not None:","    if False:")],
"the edge the other way":[(G,"    if distance_nm > reach_nm","    if distance_nm + 0.05 > reach_nm")],
"the doubt by another height":[(O,"reach_nm(lookout.height_of_eye_m, SAIL_HEIGHT_M, vis, daylight)","reach_nm(lookout.height_of_eye_m, 16.0, vis, daylight)")]}
def go(j):
    i,(n,es)=j; t=S/"copies"/f"v{i}"; shutil.copytree(S/"h",t,ignore=shutil.ignore_patterns(".git"))
    for f,a,b in es:
        s=(t/f).read_text(); assert s.count(a)==1,(n,s.count(a),a); (t/f).write_text(s.replace(a,b))
    subprocess.run(["bash",str(S/"t.sh"),f"copies/v{i}",f"p55-{i}","200","1","tests/test_sight.py"]); o=(S/"o26"/f"p55-{i}").read_text(); shutil.rmtree(t)
    return f"{n} | {[l for l in o.splitlines() if ' passed' in l or ' failed' in l][-1:]} | {sorted(set(x[:75] for x in re.findall(r'^FAILED .*?::(\w+)',o,re.M)))[:3]}"
shutil.rmtree(S/"copies",ignore_errors=True); (S/"copies").mkdir()
with ThreadPoolExecutor(2) as ex:
    for r in ex.map(go,enumerate(P.items())): print(r,flush=True)
```
