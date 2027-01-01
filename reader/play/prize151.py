import os,sys; sys.path.insert(0,os.getcwd())
from tests.test_ports import FALMOUTH_OUTER, at_anchor_in
from freesail.world import crews as K
w=at_anchor_in(FALMOUTH_OUTER); h=w.position
def dm(x,p,n): return f"{int(abs(x))} {(abs(x)-int(abs(x)))*60:.2f} {p if x>=0 else n}"
for t in (f'ship: a merchant brig "Fly" of France at {dm(h.lat_deg+.002,"N","S")} {dm(h.lon_deg,"E","W")}, bound for Falmouth, intent: bound for Falmouth','ship "Fly": order come to an anchor'): w.world_order(t)
w.run(600); print(w.world_order('ship "Fly": a prize of the Amazon').text[:140]); w.run(600)
def n(): 
    j=K.station_world(w,"Fly")[1]; return len(w.ship.extra["crew"].sailors),len(j.ship.extra["crew"].sailors)
def p(t): e=w.submit(t); print("  >",t,"->",e.text[:240]); w.run(3000); print("     heads",n(),"|",w.submit("the prize").text[:110])
print(n(),w.submit("the prize").text[:110])
for t in ("transfer ten hands to the Fly","transfer ten hands to the prize","transfer eighteen hands from the Fly","transfer eight hands from the prize"): p(t)
