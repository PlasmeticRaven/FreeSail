# ruff: noqa
"""662: told a kind alone, may the officer name a friend; and how far forward of the beam "abeam" still finds her."""
import os, sys
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.agents import tools
from freesail.agents.agent import OFFICER
from freesail.combat.guns import battery_of
from tests.test_knowledge import _officer_seated
from tests.test_sail_by_name import sails_about
TELL = "tell the officer of the watch to "
for told, said in (("engage the brig", "engage the British brig-sloop to starboard"), ("engage the brig", "engage the merchant brig to starboard"), ("engage the brig-sloop", "engage the British brig-sloop to starboard"), ("lay her aboard: the brig", "lay her aboard: the British brig-sloop"), ("lay her aboard", "lay her aboard: the British brig-sloop")):
    w = sails_about(); h = _officer_seated(w); [w.submit(x) for x in ("beat to quarters", "clear for action")]; w.run(900); e = w.submit(TELL + told); print(repr(told), "->", repr(said), "| told:", e.kind, "| may:", tools.told_order(w, OFFICER, said), "|", str(tools.call(w, OFFICER, "submit_order", {"text": said}))[:260], "| the guns laid on", battery_of(w.ship).target)
if "abeam" in sys.argv:
    for b in (20.0, 35.0, 45.0, 60.0, 75.0):
        w = sails_about((("raven", "Raven", "brig-sloop", "france", b, 0.3),)); h = _officer_seated(w); w.run(5); i = w.lookout._fit_to_fight("the sail", w)[0]; w.submit(TELL + f"engage the brig {i['relative']}"); print("the one brig lies", i["relative"], i["bearing"], "head", round(w.ship.dyn.heading * 57.2958), "| told so; 'abeam': may", tools.told_order(w, OFFICER, "engage the brig abeam to starboard"), "| the words alone find", [x["id"] for x in w.lookout._fit_to_fight("the brig abeam", w)])
