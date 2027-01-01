# ruff: noqa
"""After its leaving the taken model is asked for its consent again and answers: written on the kept
seat; and both seats leave in one second. Each road."""
import json, os, sys
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.agents.harness import leavings_on, seating
from freesail.agents.agent import OPT_OUT_TOKEN
from freesail.agents.model import Reply
from freesail.api.session import ship_factory
from freesail.core import replay
from tests.test_replies_placed import strike_scene
def facts(v, rid, who):
    x = v.hulls[rid]; rule = seating(v, "lookout", who)
    return ([(e.tick, e.kind, e.text) for e in x.log], [(e.tick, e.kind, e.text) for e in v.log], [(k, h.agent.state, [(a.how, a.asked) for a in leavings_on(h)]) for k, h in x.agents.items()], json.dumps(x.state(), default=str), x.captain.seated, (rule.ok, rule.ask_again))
for name in ("yes", "no", "both leave"):
    w, r, _ = strike_scene(1930); kept, ours = r.agents["captain, taken in the prize"], r.agents["captain"]
    kept.heard_after_release(Reply(text=OPT_OUT_TOKEN), kept.model_name)
    if name == "both leave": ours.door_act("leave", "", "the token")
    w.run(30)
    if name != "both leave": kept.door_act("asked", kept.model_name, name)
    w.run(60); play = facts(w, r.id, kept.model_name); print("##", name, play[2], "seated", play[4], "ok, asked again", play[5])
    d = json.loads(json.dumps(w.save()))
    for road in (replay.BY_TRANSCRIPT, replay.BY_ACTS):
        f = facts(replay.replay(json.loads(json.dumps(d)), ship_factory, road=road), r.id, kept.model_name)
        print("   ", road, "AS PLAYED" if f == play else [i for i in range(6) if f[i] != play[i]], flush=True)
