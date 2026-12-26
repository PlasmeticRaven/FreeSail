"""V33: the fastest clock with four far ships that have someone seated, by the cap and always."""
import sys, time
sys.path[:0] = ["tests", "."]
from unittest.mock import MagicMock
from test_crews import hove_to_world, put
from freesail.world import crews as K
for n, word in ((0, "by the cap"), (4, "by the cap"), (4, "always")):
    w = hove_to_world()
    w.crewed_settings = {"cap": 8, "stationed": word}
    for i in range(n):
        put(w, "merchant brig", "britain", f"49 {50+3*i} N 5 30 W", "bound for Falmouth", "bound for Falmouth", name=f"B{i}")
        _, crew = K.station_world(w, f"B{i}")
        m = MagicMock(); m.agent.released = False; crew.agents["captain"] = m
    w.run(121); a = len(K.crewed(w)); best = 0
    for _ in range(3):
        t = time.perf_counter(); w.run(600); best = max(best, 600 / (time.perf_counter() - t))
    print(n, word, "awake", a, f"{best:.0f} game seconds a second", flush=True)
