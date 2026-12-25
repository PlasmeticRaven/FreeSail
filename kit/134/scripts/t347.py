import sys; sys.path.insert(0,'tests')
from datetime import datetime
import test_ports as T
from freesail.world.sights import greenwich_time
for h in (0,3,6,9,12,15):
    w=T.at_anchor_in(T.CARRICK_ROAD,start=datetime(1805,6,10,h,0),cargo={"purse_pounds":100.0},wind=0.0)
    T._pilot_aboard(w)
    p=w.dealings.ports["falmouth"]
    now=greenwich_time(w)
    print(h,p.tide.get("leave_on"),p.tide.get("enter_on"),w.dealings._stream_turn(p,now,False),w.dealings._stream_turn(p,now,True))
    e=w.submit("get under way"); print(e.kind,e.text)
    w.run(120)
    print([ (x.tick,x.text) for x in T.events(w,"port.pilot_tide")])
    print(w.submit("ask the pilot how to go out").text)
