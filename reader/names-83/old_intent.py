# ruff: noqa
"""A seated captain's intent changed in a game of the trunk's (who was not told), saved at once, and
forty minutes on. argv: save|open DIR"""
import json, os, sys
from pathlib import Path
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
from freesail.agents import Fake, Harness, SamplingPolicy
from freesail.agents.agent import captain
from freesail.agents.fake import call
from freesail.agents.model import Reply
from freesail.api.session import ship_factory
from freesail.core import replay
from tests.test_knowledge import world_at
d = Path(sys.argv[2]); d.mkdir(exist_ok=True)
L = lambda v: json.loads(json.dumps([[(e.tick, e.kind, e.text) for e in v.log], [(e.tick, e.kind, e.text) for e in v.vessels.find("X").crew.log]]))
if sys.argv[1] == "save":
    w = world_at({"lat_deg": 49.5, "lon_deg": -5.5}); w.submit("heave to"); w.world_order('ship: a corvette "X" of Britain at 49 30.3 N 5 30 W, bound for Falmouth', "t"); w.world_order('ship "X": intent bound for Falmouth', "t"); w.run(61); b = w.vessels.find("X").crew
    h = Harness(b, captain(SamplingPolicy.in_lockstep(600, "urgent", "urgent"), world=b), Fake([Reply(calls=(call("stand_by", until="eight bells"),))], loop=True), save=lambda *_: None); h.model_name = "a made-up captain"; h.start(); w.run(70)
    w.world_order('ship "X": intent bound for Plymouth', "t"); F = {}
    for n in ("at once", "later"): replay.save_to_file(w, d / f"{n}.json", checkpoint=True); F[n] = L(w); (d / "f.json").write_text(json.dumps(F)); w.run(2400); print(n, h.agent.samples, h.agent.word)
else:
    F = json.loads((d / "f.json").read_text())
    for n in F:
        for road in ("checkpoint", "the loader, as another build's", replay.BY_TRANSCRIPT, replay.BY_ACTS):
            said = ""
            if road == "checkpoint": v, r = replay.load_report(d / f"{n}.json", ship_factory)
            elif road.startswith("the"): x = json.loads((d / f"{n}.json").read_text()); o = {"name": "m8a", "rules": "0" * 16}; x["build"], x["builds"] = o, [o]; (d / "o.json").write_text(json.dumps(x)); v, r = replay.load_report(d / "o.json", ship_factory); said = f"{r.road} {[y[:160] for y in r.words if 'parted' in y]}"
            else: v = replay.replay(json.loads((d / f"{n}.json").read_text()), ship_factory, road=road)
            l = L(v); k = v.vessels.find("X").crew.agents["captain"]; print(n, "|", road, said, "| ours", l[0] == F[n][0], "hers", l[1] == F[n][1], [[a for a in l[1] if a not in F[n][1]][:2], [a for a in F[n][1] if a not in l[1]][:2]], "| waiting word", k.agent.word, flush=True)
