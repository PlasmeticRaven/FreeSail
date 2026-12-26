# ruff: noqa
"""The scenario's own script holds the seat, at a minute: given again by the scenario at a replay, and the entry kept from the inputs. Once? python scenario.py"""
import sys; sys.argv=[sys.argv[0],"claude","nobody"]
from seat import *
import seat as M
w=granted(directed(),Path(tempfile.mkdtemp())); w.consent_records_dir=str(w.consent_records_dir)
from datetime import timedelta; w.scenario.world_orders=[{"at":(w.scenario.start_time+timedelta(seconds=60)).isoformat(),"order":order("lookout")}]; w._scenario_orders=[(60,order("lookout"))]; w._scenario_order_i=0; w.run(300)
print("held",[(s["door"],s["number"]) for s in (w.director_seats or {}).values()],"entries",inp(w).count("seat_door"),[e.text[:90] for e in w.log if "seat" in e.text][:2])
p=Path(tempfile.mkdtemp())/"a.json"; replay.save_to_file(w,p); s0=state(w)
for road in("checkpoint","transcript","acts"): g,r=opened(p,road); print(road,r.how,[a==b for a,b in zip(state(g),s0)],"entries",inp(g).count("seat_door"))
