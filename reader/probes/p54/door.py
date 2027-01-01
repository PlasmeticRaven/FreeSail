import sys, json
sys.path[:0]=[__file__.rsplit("/",1)[0]]
from night import *
from freesail.agents import tools
from tests.test_ship_lost_in_the_replay import _held_by
w,c,t=scene(1.9,0,0); h=_held_by(w,"officer of the watch","our officer"); w.submit("make the signal to tack"); w.run(600)
print("player:",w.submit("the signals").text)
for a in ({"names":["the signals"]},{"names":"the signals"}):
    r=tools.call(w,"officer of the watch","readings",a); print("officer:",json.dumps(r,default=str)[:700])
r=tools.call(w,"officer of the watch","read_log",{}); print("log:",[x for x in json.dumps(r,default=str).split("\\n") if "light" in x][:3] or [s for s in json.dumps(r,default=str).split('"') if "answers the signal" in s][:2])
s=json.dumps(tools.call(w,"officer of the watch","state",{}),default=str); print("state holds:",{n:s.count(n) for n in ("Harpy","ship-1","brig")}, [s[max(0,i-150):i+120] for i in [s.find("answers the signal")]])
print("act:",tools.call(w,"officer of the watch","submit_order",{"text":"make the signal to alter the course to starboard"}) if True else "")
