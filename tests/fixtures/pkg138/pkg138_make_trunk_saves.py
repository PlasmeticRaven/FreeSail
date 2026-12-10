"""Made on the trunk (88b5477) by its own save call: the fixtures of package 138's truths 7-903
and 7-909. Run from the trunk's checkout: python make_trunk_saves.py OUTDIR"""

import json
import sys
from pathlib import Path

from freesail.agents import Harness, Reply, SamplingPolicy
from freesail.agents.agent import captain, officer
from freesail.agents.fake import Fake, call
from freesail.agents.remote import RemoteModel
from freesail.api.session import make_world
from freesail.core import replay
from freesail.core.world import Scenario

out = Path(sys.argv[1])
FRIGATE = "data/ships/frigate-36.yaml"
sc = Scenario(
    wind_from_deg=0.0, wind_speed_kn=14, gustiness=0.0, variability=0.0, ship_heading_deg=90.0
)
# with two stations behind doors that answer late
world = make_world(7, FRIGATE, sc)
every = SamplingPolicy.in_lockstep(600, "notable", "urgent")
cap = Harness(world, captain(every, world=world), RemoteModel(), save=lambda w, why: None)
cap.model_name, cap.door = "the fake captain", "mcp"
cap.start()
off = Harness(world, officer(every, world=world), RemoteModel(), save=lambda w, why: None)
off.model_name, off.door = "the fake officer", "mcp"
off.start()
capf = Fake(
    [
        Reply(calls=(call("submit_order", text="you have the deck"),)),
        Reply(
            calls=(
                call("submit_order", text="you may tack ship if the land closes within two miles"),
            )
        ),
        Reply(calls=(call("stand_by", until="eight bells"),)),
    ],
    when_done=Reply(calls=(call("stand_by", until="eight bells"),)),
)
offf = Fake(
    [
        Reply(calls=(call("submit_order", text="set the topsails"),)),
        Reply(
            calls=(
                call(
                    "handover_note",
                    note=(
                        "Topsails set, the wind steady at north; the captain allows a tack if "
                        "the land closes."
                    ),
                ),
            )
        ),
    ],
    when_done=Reply(calls=(call("stand_by", until="a notable event"),)),
)
for _ in range(1800):
    world.tick()
    t = world.clock.tick
    if t % 20 == 0:
        if t % 200 == 0:
            world.submit("set the moonrakers")  # refused: an input and no order
        pairs = [(off, offf), (cap, capf)] if t % 40 == 0 else [(cap, capf), (off, offf)]
        for h, f in pairs:
            if h.open_sample is not None and not h.agent.released:
                h.deliver(f.reply(h.turns))
replay.save_to_file(world, out / "pkg138-trunk-two-stations.json", checkpoint=False)

# the play's log as it was watched, which the save does not hold, for the truth to read
(out / "pkg138-trunk-two-stations.log.json").write_text(
    json.dumps(
        {
            "digest": world.log.digest(),
            "lines": [[e.tick, e.kind, e.text] for e in world.log],
            "grants": [g.said() for g in off.grants()],
            "deck": off.agent.deck,
        },
        indent=1,
    )
)
# and a game with no station
world = make_world(7, FRIGATE, sc)
world.submit("set the topsails")
world.run(600)
world.submit("set the courses")
world.run(600)
replay.save_to_file(world, out / "pkg138-trunk-no-station.json", checkpoint=False)
(out / "pkg138-trunk-no-station.log.json").write_text(
    json.dumps({"digest": world.log.digest(), "lines": len(world.log)})
)
print("made")
