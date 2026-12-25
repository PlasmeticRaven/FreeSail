# ruff: noqa
"""A save in which the court's day had come and gone unheard: python old_court.py make|open <file> ; the day is brought on by hand"""
import sys
from pathlib import Path
from company import start, prize
from freesail.core import replay
from freesail.api.session import ship_factory
p=Path(sys.argv[2]); words=lambda w,q:(w.readings.value(q) or {}).get("words")
if sys.argv[1]=="make":
    w=start(50.06,-4.97,when="1805-06-12T04:00"); w.submit("heave to"); h=prize(w)
    while not (h.vessel.prize or {}).get("court_due") and w.clock.tick<4*3600: w.run(60)
    j=[j for j in h.dealings.jobs if j.kind=="prize_court"]; print("court_due",h.vessel.prize["court_due"],"jobs",len(j),w.clock.tick)
    j[0].due_tick=w.clock.tick+30; h.vessel.prize["court_due"]=w.clock.tick+30
    w.run(180); print("jobs",[j.kind for j in h.dealings.jobs],"court",h.vessel.prize.get("court"),"purse",w.purse.pounds,words(w,"prize")); replay.save_to_file(w,p)
else:
    w,r=replay.load_report(p,ship_factory,replay_anyway=True); h=prize(w); print(r.how,[x[:150] for x in r.words]); n=len(w.log); t=w.clock.tick
    w.run(3600); jobs=[j for j in h.dealings.jobs if j.kind=="prize_court"]; print("an hour on: jobs",[(j.kind,j.due_tick-w.clock.tick) for j in jobs],"court",h.vessel.prize.get("court"),"purse",w.purse.pounds,"|",words(w,"prize"))
    if jobs:
        jobs[0].due_tick=w.clock.tick+30; w.run(120); print("the new day come:",(h.vessel.prize.get("court") or {}).get("sentence"),"purse",w.purse.pounds,words(w,"prize"))
    print("told",[e.text for e in w.log[n:] if e.kind.startswith(("prize","squadron"))][:6],"| hers",[e.text for e in h.log if e.kind.startswith("prize.court")])
