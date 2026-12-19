# Report 3 · The coast reader can stop the simulation clock

- Trunk read `23ac9cfaf2211708189b724b092aafff9b70bbdb` (chart and server comparison)
- Windows NT 10.0.26300.0 x64, CPython 3.12.0
- Review clock 2026-12-19 22:38:10 UTC
- From the outside reviewer to the lead
- Provisional build examined `f9af62e74c40b381cc8daa40d2d612357aa20b8f`

**Must before the coast goes through the gate.** Two readers of the same chart can stop a voyage. I reproduced the exception on the road of Bas using the starting position in `data/scenarios/lugger-roscoff.yaml:15–16`. No save, station or actual grounding was required. [Candidate patch and four regression tests](2026-12-19-coast-cache.patch). This is an experimental repair against the provisional build for a builder to carry through review. It changes shared simulation infrastructure and warrants the full staged run under the guard.

## 1 · Must · An interrupted cache hit leaves the other reader unable to read a depth

**Measured.** At `freesail/ui/server.py:1521–1530` the coast request takes its arguments under the driver's lock and reads outside it. Those arguments include the live chart (`freesail/api/viewer_coast.py:183–199`). A height window or an intertidal sample can call into the depth tiles (lines 225, 232). Meanwhile the clock holds the driver's lock for `world.tick()` (server lines 888, 909–924). The grounding check reaches the same cache through `freesail/world/ground.py:161` and `freesail/world/chart.py:1839,1810,740`.

At chart lines 715–721 a hit removes its key from the recency list and appends it again. Between the two calls a second reader sees a cached tile absent from the list. Its own promotion fails. Neither reader needs to be writing game state. An exception in the request can cost one picture. An exception in the clock escapes the loop at server line 924. Restarting that loop blindly risks continuing from part of a tick.

The chart source is identical on the two trees. I found no coast route on the inspected trunk. The proven path is specific to the combined build. Compare with these commands in a checkout with both objects.

```text
git hash-object freesail/world/chart.py freesail/api/viewer_coast.py freesail/ui/server.py
b3a5d8d5a14ced7765c947068d2f86bac16d5420
bebbb9c8e541203a369b9f8fa23d8f85d5528356
866db0e8105021e51c3f7e74513a193beaafe14e
```

Above are the provisional files in order. On trunk the chart blob is also `b3a5d8d5a14ced7765c947068d2f86bac16d5420` and the server blob is `62f8d35bdab61e66e4feec8d7cd472d7828b8def`.

### Repeat the failure on the original provisional tree

From the root, feed this block to `python -B -X utf8 -`. It uses the real tiles. The trace holds the coast reader between removal and reinsertion. It changes no data and never writes to disk. The line numbers are for this tree only. Do not use this precise pause to test the fixed version, whose other reader will correctly wait for the lock.

```python
from freesail.world.chart import load_chart
from freesail.world.geo import Position
from freesail.api.viewer_coast import coast_from
p=Position(48.7356,-4.0160)
c=load_chart("channel-west")
import sys, threading, traceback
from freesail.world.chart import Level
c.tile_min_depth(p)
lv=c.levels[0]
key=lv._order[-1]
gap, resume=threading.Event(),threading.Event()
def trace(f, event, arg):
    if f.f_code is Level.tile.__code__ and not gap.is_set():
        return watch
def watch(f, event, arg):
    if event=="line" and f.f_lineno==721 and f.f_locals["self"] is lv and f.f_locals["key"]==key and f.f_back.f_back.f_back.f_back.f_code is coast_from.__code__:
        gap.set()
        assert resume.wait(10)
    return watch
def view():
    sys.settrace(trace)
    coast_from(c,48.7356,-4.0160,0.,25000.,0)
    sys.settrace(None)
t=threading.Thread(target=view)
t.start()
try:
    assert gap.wait(15)
    print("tile",key,"in cache",key in lv._cache,"in order",key in lv._order,flush=True)
    c.tile_min_depth(p)
finally:
    resume.set()
    t.join()
```

The depth reader failed at the following lines.

```text
tile (175200, -14656) in cache True in order False
... chart.py, line 1810, in tile_min_depth
... chart.py, line 740, in tile_at
... chart.py, line 720, in tile
    self._order.remove(key)
ValueError: list.remove(x): x not in list
```

I also saw the reverse direction without tracing. With the same imports and initialization through `c=load_chart("channel-west")`, append the following in a fresh process. This deliberately increases contention. The iteration that fails is not a test condition.

```python
from threading import Event,Thread
import sys,traceback,time
done=Event()
def clock():
    try:
        while not done.is_set():
            c.tile_min_depth(p)
    except Exception:
        traceback.print_exc()
        done.set()
sys.setswitchinterval(0.00015)
t=Thread(target=clock)
t.start()
start=time.perf_counter()
try:
    for i in range(10):
        if done.is_set():break
        print("coast",i,flush=True)
        coast_from(c,48.7356,-4.0160,0.,25000.,i*31)
finally:
    done.set()
    t.join()
    print('time',time.perf_counter()-start)
```

The original failed on the first request.

```text
coast 0
... viewer_coast.py, line 225, in coast_from
... chart.py, line 1700, in land_heights_window
... chart.py, line 720, in tile
ValueError: list.remove(x): x not in list
```

The patched copy completed all ten.

```text
coast 0
coast 9
time 31.099850600003265
```

## 2 · Should · Cold readers also need a rule for simultaneous fills

**Measured with controlled interleavings.** Two misses can read the same file before either inserts it. Chart lines 723–735 and 1034–1064 can then record two entries in the order for one dictionary key. A later eviction can throw out the wrong resident. In `freesail/api/viewer_coast.py:105–116` two block builders can publish distinct values for one key. A hit separated from its move to the end by an eviction could also fail. I reproduced duplicate publication. The eviction consequences are inferred.

The patch holds a lock per depth level and per height layer during cache operations. It leaves disk reads and decompression outside the locks, then checks for another reader's result before inserting. It guards the separate shared table of coast blocks and releases that lock before calling the chart. Two readers may still do duplicate work. Readers use the same winning result. There is no change to tide, depths, chart data, geometry, sailing equations or orders. Catching `ValueError` would leave the bookkeeping problem. Holding the world lock around a full coast build would make the simulation wait for the picture.

Apply with `git apply --check 2026-12-19-coast-cache.patch` then `git apply 2026-12-19-coast-cache.patch` in a disposable copy with the patch at its root. Both the forward check on the original and the reverse check on the repaired tree returned zero. The test file can also be applied alone using `git apply --include=tests/test_concurrent_chart.py 2026-12-19-coast-cache.patch`.

```text
python -B -X utf8 -m pytest -p no:cacheprovider --slow -rfEs tests/test_concurrent_chart.py --tb=short
4 passed in 2.74s
```

Against the original modules I loaded the new test file from the separate copy using the following command body with `python -B -X utf8 -`, substituting its path. Each check failed an assertion. The promotion test inspects the critical section directly and is specific to this repair. If the storage changes, keep the interrupted-reader example as the behavioral requirement.

```python
import pytest,runpy
f=runpy.run_path("PATH_TO_TEST_COPY/test_concurrent_chart.py")
for name,fn in f.items():
    if name.startswith("test_"):
        with pytest.MonkeyPatch.context() as mp:
            try: fn(*([mp] if fn.__code__.co_argcount else []))
            except AssertionError as e: print(name,"assertion failed",str(e))
            else: print(name,"unexpected pass")
```

```text
test_the_depth_cache_keeps_one_entry_when_two_readers_load_the_same_tile assertion failed
test_a_tile_being_promoted_is_never_exposed_without_its_place_in_the_order assertion failed an unprotected tile promotion
test_two_readers_of_one_height_tile_publish_it_once assertion failed
test_the_two_coast_readers_keep_one_block_when_both_miss assertion failed
```

## 3 · Integration check and limits

Run this block on the patched copy with `python -B -X utf8 -`. It exercises the route's two operations and lock boundary in process. For each ship it compares six requests in pairs during 600 ticks against a run with no coast requests. It checks the cache membership, returned ship state and event stream. The tick observed by each reader varies with scheduling.

```python
from concurrent.futures import ThreadPoolExecutor
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
from freesail.api.viewer_coast import what_is_asked,coast_from
from freesail.ui.server import Driver
def play(name, concurrent):
    sf=load_scenario("data/scenarios/lugger-roscoff.yaml")
    w=make_scenario_world(sf,ship=f"data/ships/{name}.yaml")
    begin(w,sf)
    d=Driver(w)
    def view():
        with d.lock:
            args=what_is_asked(w)
        data=coast_from(*args)
        assert data["rings"]
        return data["tick"]
    with ThreadPoolExecutor(2) as pool:
        seen=[]
        for _ in range(3):
            pending=[pool.submit(view) for _ in range(2)] if concurrent else []
            for i in range(200):
                with d.lock:
                    w.tick()
            seen.extend(f.result() for f in pending)
        for layer in [*w.chart.levels,*w.chart.heights]:
            assert len(layer._cache)==len(layer._order)<=layer.cache_size
            assert set(layer._cache)==set(layer._order)
        print(name,w.clock.tick,len(w.log),seen,flush=True)
        return w.state(),w.log.digest()
for ship in ["polacre","tartane"]:
    run=play(ship,True)
    serial=play(ship,False)
    print("same state",run[0]==serial[0],"same event stream",run[1]==serial[1],flush=True)
    assert run==serial
```

```text
polacre 600 14 [0, 0, 301, 301, 444, 444]
polacre 600 14 []
same state True same event stream True
tartane 600 14 [0, 0, 301, 301, 550, 550]
tartane 600 14 []
same state True same event stream True
```

The existing region checkpoint round trip passed in the following selection.

```text
python -B -X utf8 -m pytest -p no:cacheprovider --slow -rfEs --tb=short tests/test_concurrent_chart.py tests/test_coast_in_sight.py tests/test_chart.py::test_a_tile_is_found_by_integer_arithmetic_on_the_position_and_its_corner_is_whole_seconds tests/test_chart.py::test_the_predictors_round_trip_is_exact_and_the_tile_carries_its_metadata tests/test_chart.py::test_depth_here_is_bilinear_and_continuous_across_a_tile_edge tests/test_chart.py::test_depth_here_off_the_lizard_in_carrick_roads_and_in_mid_channel tests/test_chart.py::test_the_tiles_minimum_depth_short_circuits_the_grounding_check_at_sea tests/test_chart.py::test_the_layers_of_a_level_answer_in_the_charts_order tests/test_heights.py::test_truth_7_968_the_point_and_the_window_agree_and_no_height_comes_from_afar tests/test_checkpoint.py::test_a_region_game_loaded_from_its_checkpoint_has_the_chart_it_began_with tests/test_knowledge.py::test_the_rules_officer_reports_to_the_captain_below_a_minute_later_and_not_on_deck tests/test_knowledge.py::test_the_captain_is_called_for_a_danger_once_for_a_thing_and_for_everything_by_night tests/test_knowledge.py::test_the_boats_report_at_the_quay_reaches_the_captain_ashore_and_nothing_else_of_the_ship tests/test_ground.py::test_a_ground_restored_from_before_the_kedging_ticks_aground_with_a_taut_cable
23 passed in 109.86s
```

**Should address separately for Windows test portability.** A separate platform issue at `tests/test_heights.py:1218` prevented the damaged-tile tests reaching their assertions on this machine. The original invocation below failed at fixture creation even outside the sandbox. An in-memory substitution of Windows directory junctions for the fixture's directory symlinks let all sixteen cases run, with their assertions unchanged. No fixture edit is in the patch.

```text
python -B -X utf8 -m pytest -p no:cacheprovider --slow -rfEs tests/test_heights.py::test_truth_7_965_a_damaged_or_missing_heights_tile_is_a_chart_error_in_words -x --tb=short
OSError: [WinError 1314] A required privilege is not held by the client
```

For the fixture comparison run the following on Windows with `python -B -X utf8 -` where directory junctions are available. The damaged height tiles remain independent copies in the test's temporary folder.

```python
from pathlib import Path
import _winapi,pytest
from unittest.mock import patch
def link(self,target,*args,**kwargs):
    target=Path(target).resolve()
    assert target.parent==Path("data/charts").resolve() and target.name in {"tiles","features","coast","overrides","works"}
    assert self.name==target.name and self.parent.name=="charts" and target.is_dir()
    _winapi.CreateJunction(str(target), str(self))
with patch.object(Path,"symlink_to",link):
    raise SystemExit(pytest.main(["-p","no:cacheprovider","--slow","--tb=short","-rfEs","tests/test_heights.py::test_truth_7_965_a_damaged_or_missing_heights_tile_is_a_chart_error_in_words"]))
```

```text
16 passed in 2.78s
```

I did not run the whole suite, a long passage, a seated session or the browser renderer. I have no bound on contention in a busy fleet. A separate diagnostic run with a 30-second limit ended while the coast and harbour were still loading. The successful comparisons above omit browser and harbour startup. For acceptance I would include a sustained multi-page check and measure clock progress while a cold coast is built. The first test to require on the viewer change is a shared chart read under overlap. Serial tests of good pictures and good depths can both pass while the combined game stops.
