# ruff: noqa
"""A trader in port, her captain let go and seated again with no order given: python purse.py make <dir> | sail <dir>"""
import sys
from pathlib import Path
from freesail.agents import Fake
from freesail.agents.model import Reply
from freesail.core import replay
from freesail.api.session import ship_factory
d=Path(sys.argv[2]); d.mkdir(exist_ok=True); purse=lambda w:w.readings.value("purse")["pounds"]
if sys.argv[1]=="make":
    from tests.test_captain import INTENT, captain_of_the_ship, scenario_world, seated
    for n in ("again","down","ordered"):
        w=scenario_world(INTENT); h,_=seated(w,captain_of_the_ship(then_silent=True),patience=10**6); h.save_fn=lambda *_:None; w.run(30); h.door_act("stand_down","to rest","its own word")
        if n!="down": h.reseat(Fake([lambda l,t:Reply()],loop=True),identity="another",door="mcp"); h.save_fn=lambda *_:None
        if n=="ordered":
            from freesail.agents import tools as T
            print(str(T.call(w,"captain","submit_order",{"text":"heave the lead"}))[:80])
        replay.save_to_file(w,d/f"{n}.json"); c=w.captain; print(n,"made",purse(w),(c.seated,c.stand_in,c.commands))
else:
    for n in ("again","down","ordered"):
        w,r=replay.load_report(d/f"{n}.json",ship_factory); c=w.captain; m=(c.seated,c.stand_in,c.commands); k=len(w.log); w.run(1500)
        print(n,r.how,m,"purse after 25 min",purse(w),[e.text[:70] for e in list(w.log)[k:] if e.kind.startswith("market.")][:2],"|",[t[:120] for t in r.words if "s captain's station" in t])
