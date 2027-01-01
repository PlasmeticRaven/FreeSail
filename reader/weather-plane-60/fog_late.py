# ruff: noqa
"""A fog that closed (or opened) while the captain was in his boat: is it told as news when he comes aboard?"""
import sys
from pathlib import Path
R=Path.cwd(); sys.path[:0]=[str(R),str(R/"tests")]
from tests.test_crews import world_at
w=world_at(49.5,-5.5,climatology=True); w.submit("set plain sail"); w.submit("heave to"); f=w.first_hull
pin=lambda v,x="fog": setattr(f.scenario,"sky",{"sky":"thick","weather":x,"visibility":v})
w.run(60); pin("a mile"); w.run(1800); n0=len(f.log)
for a,b in (("a mile","a cable"),("a cable","a mile")):
    print("==",a,"to",b); print("  ",w.submit("go to the launch").text[:40]); w.run(60); pin(b); w.run(600); k=len(f.log); t=w.clock.tick; w.submit("come alongside"); w.run(2400); print("   aboard",w.own is f,f.conditions.visibility,"| said of the weather after he came:",[(e.tick-t,e.kind,e.text) for e in list(f.log)[k:] if e.kind.startswith("weather")])
