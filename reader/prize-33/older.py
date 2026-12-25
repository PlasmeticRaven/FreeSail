# ruff: noqa
"""A save of the tip before, made while the officer waits for his cast ('before') and after the anchor took it ('after'): opened here by both roads. python older.py <dir>"""
import sys
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
O="officer of the watch"; d=Path(sys.argv[1])
for n in ("before","after"):
    for f in (d/f"{n}.json",d/f"{n}-r.json"):
        v,r=replay.load_report(f,ship_factory,replay_anyway=True); a=v.agents[O]; w0=a.agent.stand_by.words if a.agent.stand_by else None
        k=len(v.log)
        if n=="before": v.submit("come to an anchor")
        v.run(300); print(n,r.how,"| he waited until",w0,"| then",[(x.tick,x.severity.value,x.text[:140]) for x in list(v.log)[k:] if x.kind in("work.belayed","agent.resumed")][:3],"| now",a.agent.state,a.agent.stand_by.words if a.agent.stand_by else None,"|",[x[:150] for x in r.words][:2])
