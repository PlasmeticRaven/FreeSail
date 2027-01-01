# ruff: noqa
"""The repository's own strike scene played to ticks by argv, saved as doors.py saves. argv: out ticks.."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.getcwd())
from freesail.core import replay  # noqa: E402
from tests.test_replies_placed import lines, strike_scene  # noqa: E402

out = Path(sys.argv[1]) / "kept"
out.mkdir(parents=True, exist_ok=True)
facts = {}
for n in map(int, sys.argv[2:]):
    w, ren, struck = strike_scene(n)
    replay.save_to_file(w, out / f"{n}.json", checkpoint=True)
    facts[str(n)] = dict(tick=w.clock.tick, ours=lines(w), hers=lines(ren), state=w.state(),
                         her_state=ren.state())
    print(n, "struck", struck, [(k, h.model_name, h.agent.state) for k, h in ren.agents.items()],
          list(w.agents))
    for e in ren.log:
        if e.tick > 1900:
            print("   ", e.tick, e.kind, e.text[:140])
(out / "facts.json").write_text(json.dumps(facts, default=str))
