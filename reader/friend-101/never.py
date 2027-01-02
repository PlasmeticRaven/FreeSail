# ruff: noqa
"""662's successor: an officer told a kind alone names a friend by every other handle of hers; the friend alone about; and a far stranger not yet made out."""
import os, sys
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.agents import tools
from freesail.agents.agent import OFFICER
from freesail.combat.guns import battery_of
from tests.test_knowledge import _officer_seated
from tests.test_sail_by_name import sails_about
TELL = "tell the officer of the watch to "
F = ("raven", "Raven", "brig-sloop", "france", 45.0, 0.30); B = ("swift", "Swift", "brig-sloop", "britain", 180.0, 0.40); L = ("lion", "Lion", "corvette", "france", 315.0, 0.36); FAR = ("swift", "Swift", "brig-sloop", "britain", 180.0, 6.0)
def go(name, about, told, said, pre=()):
    w = sails_about(about); h = _officer_seated(w); [w.submit(x) for x in ("beat to quarters", "clear for action")]; w.run(900); [w.submit(p) for p in pre]
    e = w.submit(TELL + told); may = tools.told_order(w, OFFICER, said); r = str(tools.call(w, OFFICER, "submit_order", {"text": said})); print(f"{name}: {told!r} -> {said!r} | told {e.kind} | may {may} | laid on {battery_of(w.ship).target} | {r[:210]}", flush=True)
for s in ("the British brig-sloop", "the Swift", "the brig-sloop astern", "the brig-sloop on the starboard quarter", "the farther brig-sloop", "the farther", "the friend", "the British sail", "the brig-sloop under British colours", "the brig-sloop bearing S", "the second brig-sloop", "the French brig-sloop"):
    go("both", (F, B, L), "engage the brig-sloop", f"engage {s} to starboard")
    go("both, board", (F, B, L), "lay her aboard: the brig-sloop", f"lay her aboard: {s}")
go("friend alone", (B,), "engage the brig-sloop", "engage the British brig-sloop to starboard"); go("friend alone", (B,), "engage the brig-sloop", "engage the brig-sloop astern to starboard"); go("a friend and a corvette", (B, L), "engage the brig-sloop", "engage the British brig-sloop to starboard"); go("friend alone", (B,), "lay her aboard: the brig-sloop", "lay her aboard: the British brig-sloop")
go("friend far", (F, FAR), "engage the brig-sloop", "engage the farther brig-sloop to starboard"); go("friend far", (F, FAR), "engage the brig-sloop", "engage the British brig-sloop to starboard")
go("captain's word", (F, B, L), "engage the Swift", "engage the Swift to starboard"); go("captain's word", (F, B, L), "engage the British brig-sloop", "engage the Swift to starboard"); go("captain's place", (F, B, L), "engage the brig-sloop astern", "engage the British brig-sloop astern to starboard")
