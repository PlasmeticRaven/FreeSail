from tests.test_known_truths import _scenario_world, BLOCKADE, _off_station_m
w=_scenario_world(BLOCKADE); sq=w.squadrons.find("the inshore squadron"); n,nb,h=(w.vessels.find(x) for x in ("Naiad","Nimble","Hortense"))
w.run(28800); a=max(_off_station_m(w,sq).values()); w.run(21600)
print("station m",round(a),round(max(_off_station_m(w,sq).values())),"player",w.captain.state,"lines",len(w.log),w.log.digest()[:16])
print([(t,x[:70]) for t,x in sq.history if t>9000]); print("Hortense",[(t,x[:60]) for t,x in h.story][-2:]); print("Naiad",[(t,x[:150]) for t,x in n.story][-4:])
