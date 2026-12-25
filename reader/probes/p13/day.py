import json,sys,pathlib
sys.path.insert(0,'.')
from tests.test_leaving_for_good_holds import *
from tests.test_leaving_for_good_holds import _held_to
p=pathlib.Path(sys.argv[1]); p.mkdir(exist_ok=True,parents=True); p=p/'g.json'
w=frigate_world(); w.run(60); print(w.clock.stamp(), w.clock.ship_time)
record_final_at_consent(w,WATCH,GONE,'the opt_out tool','No.')
d=json.loads(json.dumps(w.save()))
# the same line, a day on: only what the words would say
from datetime import timedelta
from freesail import units
print(units.time_stamp(w.clock.ship_time+timedelta(hours=23,minutes=30)))
