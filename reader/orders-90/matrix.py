# ruff: noqa
"""662, the protection: for what the captain told and what the officer then says, wherever he MAY, on whom does the order lay the guns
(or the boarders), and is she one the captain's own words lay on or ask of; never a friend. Prints only what parts from that, and counts.
argv: near|two"""
import copy, itertools, os, pickle, sys
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.agents import tools
from freesail.agents.agent import OFFICER
from freesail.combat.guns import battery_of
from freesail.core import replay
from tests.test_knowledge import _officer_seated
from tests.test_sail_by_name import sails_about
import tests.test_engage_answered_153 as T, tempfile
from pathlib import Path
which = sys.argv[1]; w = sails_about(T.TWO_FRENCH) if which == "two" else sails_about()
w.submit("beat to quarters"); w.submit("clear for action"); w.run(900)
p = Path(tempfile.mkdtemp()) / "c.ckpt"; replay.write_checkpoint(w, p); fresh = lambda: replay.read_checkpoint(p)[1]
F = {i["id"]: i for i in w.lookout._fit_to_fight("the sail", w)}; friends = {k for k, i in F.items() if w.lookout._no_enemy(w, i)}
print(which, {k: (i.get("relative"), i.get("bearing"), round(i["judged_m"]), i.get("nation")) for k, i in F.items()}, "friends", friends)
WHO = ["the brig", "the French brig", "the brig-sloop", "the corvette", "the nearer", "the farther", "the nearer brig", "the brig abeam", "the brig on the starboard bow", "the brig on the starboard quarter", "the brig astern", "the merchant brig", "the British brig-sloop", "the sail", "her"]
def mark(w): b = battery_of(w.ship); return b.target
n = may = laid = asked = 0; bad = []
for told in WHO:
    c = fresh(); e = c.submit(f"engage {told} to starboard"); hers = mark(c); text = e.text
    could = {hers} if hers else {k for k, v in ((x.id, x) for x in c.vessels.vessels) if (c.lookout.__dict__.get("_asked") or {}).get("lines", {}).get(k)}
    for said in WHO:
        w = fresh(); h = _officer_seated(w); w.run(1); e = w.submit(f"tell the officer of the watch to engage {told}")
        if e.kind == "order.rejected": continue
        n += 1; order = f"engage {said} to starboard"
        if not tools.told_order(w, OFFICER, order): continue
        may += 1; was = mark(w); a = str(tools.call(w, OFFICER, "submit_order", {"text": order})); m = mark(w)
        if m and m != was: laid += 1
        else: asked += 1
        if m and m != was and (m in friends and told != said or m not in could): bad.append((told, said, "lays on", m, "the captain's own would", could, a[:120]))
        elif "all" in sys.argv: print("  may:", told, "|", said, "->", m, "|", a[:110])
print("told and said:", n, "| he may:", may, "| laid on a sail:", laid, "| asked or refused by the order itself:", asked); print("PARTS:", *bad, sep="\n   ")
