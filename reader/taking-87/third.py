# ruff: noqa
"""The ending of a spent seat (`stand_down_spent`) and `unseat:` by the ship's name and by the station's, for a seat with no door come, as our officer of its model is her prize master."""
import os, sys, tempfile
from pathlib import Path
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.world import seats
from tests import test_taken_captains_seat as T
import pytest
for words in ("unseat: Renard", "unseat: captain of Renard", "unseat: Renard, the director's budget of 28 samples is spent"):
    mp = pytest.MonkeyPatch(); w, ren = T._under_the_directors_seat(Path(tempfile.mkdtemp()), mp, "28 samples", comes=False); mp.undo(); w.run(200)
    (key, s), = w.director_seats.items(); m = ren.agents["captain"]; print("held", key, s, "master", m.model_name, m.agent.samples)
    print("  spent?", seats.spent(w, key), "the spent seat ended?", seats.stand_down_spent(w, key), "| still held", list(w.director_seats), "released", m.agent.released)
    e = w.world_order(words, "the owner"); print(" ", words, "->", e.data.get("result"), e.text[:200], "| released", m.agent.released); w.run(70); print("  a minute on: released", m.agent.released, list(w.director_seats))
