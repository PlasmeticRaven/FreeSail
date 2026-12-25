import sys,os; sys.path[:0]=[os.getcwd()]
import tests.test_captains as T
w=T.world_at(T.CARRICK.lat_deg,T.CARRICK.lon_deg,ship_heading_deg=200.0); w.run(60); w.submit("let go the best bower"); w.run(300); w.captain.set_intent("bound for Brest")
last=None
for _ in range(260):
    w.run(10); p=T.C.Perception.read(w); k=(p.manoeuvre,tuple(p.work_in_hand)[:3],w.at_anchor,w.captain.state)
    if k!=last: print(w.clock.tick,k); last=k
