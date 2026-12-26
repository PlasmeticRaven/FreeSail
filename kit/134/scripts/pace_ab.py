"""The four pace truths' own scenes, their figures and not only pass or fail (cwd = the tree). The floor is raised in
this process alone so that each says its figure; no test is changed."""
import re, sys, inspect
sys.path.insert(0, ".")
import tests.test_known_truths as K
K.BUILD_MACHINE_FLOOR = 1e9
out = []
for n in ("test_truth_51_the_frigate_under_the_starter_routines_ticks_at_the_build_machines_floor",
          "test_the_pace_on_the_day_under_systems_holds_truth_51s_floor",
          "test_the_pace_on_the_gates_day_with_the_region_loaded_holds_truth_51s_floor",
          "test_truth_7_159_the_pace_with_the_convoy_of_six_at_far_detail_holds_truth_51s_floor"):
    f = getattr(K, n)
    assert not inspect.signature(f).parameters, n
    try: f(); out.append(None)
    except AssertionError as e: out.append(int(re.search(r"(\d+) ticks a second", str(e))[1]))
print(sys.argv[1], *out, flush=True)
