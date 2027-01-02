# ruff: noqa
"""662: what an officer told one thing may order: old beside new (run on both trees), and what the order then does. A named case; no list of
sentences. argv: none"""
import os, sys
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.agents import tools
from freesail.agents.agent import OFFICER
from freesail.combat.guns import battery_of
from tests.test_knowledge import _officer_seated
from tests.test_sail_by_name import sails_about
import tests.test_engage_answered_153 as T
TELL = "tell the officer of the watch to "
def w_(about=None, *lines, clear=False):
    w = sails_about(about) if about else sails_about(); h = _officer_seated(w); w.run(5)
    if clear: [w.submit(x) for x in ("beat to quarters", "clear for action")]; w.run(900)
    for l in lines: e = w.submit(l); assert e.kind != "order.rejected", e.text
    return w, h
def sails(w): return [(i["id"], i.get("relative"), i.get("bearing"), round(i["judged_m"])) for i in w.lookout._fit_to_fight("the sail", w)]
w, _ = w_(); print("about:", sails(w), "| head", round(w.ship.dyn.heading, 2))
for told, order in (("engage the French brig", "engage the brig on the starboard bow to starboard"), ("engage the brig", "engage the nearer to starboard"),
    ("engage the brig on the starboard bow", "engage the brig abeam to starboard"), ("engage the brig on the starboard bow", "engage the brig abeam to larboard to starboard"), ("engage the brig on the starboard bow", "engage the brig on the larboard beam to starboard"),
    ("engage the brig on the starboard bow", "engage the brig on the larboard bow to starboard"), ("engage the brig on the starboard bow", "engage the brig astern to starboard"), ("engage the brig on the starboard bow", "engage the brig right ahead to starboard"), ("engage the brig on the starboard bow", "engage the brig bearing SW to starboard"), ("engage the brig on the starboard bow", "engage the brig distant four miles to starboard")):
    w, h = w_(None, TELL + told); may = tools.told_order(w, OFFICER, order)
    c, _h = w_(None, clear=True); e = c.submit(order); b = battery_of(c.ship)
    print(f"{told!r} -> {order!r}: the officer may: {may} | the captain giving those words himself: {e.kind} lays on {b.target} {b.engaged} | {e.text[:170]}", flush=True)
