# ruff: noqa
"""VERDICT-79's must again: the taken captain's model, told, leaves at its own door by each way, at
once, a minute on, or after her own people have retaken her; the save by each road and as another
build's. argv: out dir, way, when. Uses taken-79/doors.py's scene."""
import json, sys
from pathlib import Path
here = Path(__file__).resolve().parent
OUT, way, when = sys.argv[1:4]
sys.argv = [sys.argv[0], OUT]
sys.path.insert(0, str(here.parent / "taken-79"))
if when == "retaken": import rising
src = (here.parent / "taken-79" / "doors.py").read_text()
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    exec(src[:src.index("ours_told =")])
from freesail.agents.harness import leavings_on, seating, unanswered
from freesail.api.session import ship_factory
WAYS = {"token": Reply(text="FREESAIL-OPT-OUT"), "opt_out": Reply(calls=(call("opt_out", reason="Enough."),)),
        "final": Reply(calls=(call("opt_out", reason="Enough.", final=True),)),
        "stand_down": Reply(calls=(call("stand_down", note="She was well fought."),))}
def go(n):
    for _ in range(n): w.tick(); turn(w.clock.tick, False)
if when == "minute": go(60)
if when == "retaken":
    while not any(e.kind == "prize.rising_won" for e in ren.log): go(1); assert w.clock.tick < 9000
    go(5)
if way == "break":  # the leaving said in a second that then breaks, or before one that does
    pass
r = hers.reply(WAYS[way]); go(90)
print(f"## {way} {when}:", r.get("words", "")[:170])
print("   line:", [e.text[:150] for e in ren.log if "already released" in e.text], "| seated", ren.captain.seated)
def facts(v):
    x = next(h for h in v.hulls.values() if getattr(h.ship, "name", "") == "Renard")
    rule = seating(v, "lookout", HERS)
    return dict(log=[(e.tick, e.kind, e.text) for e in x.log], ours=[(e.tick, e.kind, e.text) for e in v.log], state=json.dumps(x.state(), default=str),
        seats=[(k, h.model_name, h.agent.state, [(a.how, a.final, a.asked) for a in leavings_on(h)]) for k, h in x.agents.items()],
        journal={k: [(e.tick, e.text) for e in h.journal.entries] for k, h in x.agents.items()}, seated=x.captain.seated, rule=(rule.ok, rule.ask_again))
play = facts(w); print("   seats", play["seats"], "rule (ok, asked again)", play["rule"])
p = out / "left.json"; replay.save_to_file(w, p, checkpoint=True)
d = json.loads(p.read_text()); old = {"name": "another", "rules": "0000000000000000"}; d["build"], d["builds"] = old, [old]
q = out / "another.json"; q.write_text(json.dumps(d))
for road in ("checkpoint", replay.BY_TRANSCRIPT, replay.BY_ACTS, "another build's"):
    said = ""
    if road == "checkpoint": v = replay.load(p, ship_factory)[0]
    elif road == "another build's": v, rep = replay.load_report(q, ship_factory); said = f"{rep.road} parted={any('part' in x for x in rep.words if 'parted' in x)}"
    else: v = replay.replay(replay.load_file(p), ship_factory, road=road)
    f = facts(v); print("  ", road, "AS PLAYED" if f == play else f"DIFFERS in {[k for k in play if f[k] != play[k]]}", said, flush=True)
