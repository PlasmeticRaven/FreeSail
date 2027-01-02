"""V83: our boat by night: `pull for` each kind of ship by her lantern, by distance: under our orders, we under hers, our prize, a stranger hailed, our own ship; dark too; the answer, its data, and how the boat closes. From a tree's root."""
import sys; sys.argv=['x']; exec(open("/tmp/claude-0/s/189813301343/scratchpad/p82/consort.py").read().split('def world')[0])
from freesail.world.geo import bearing_and_distance as bd
def go(kind,nm,lamp,order_="pull for the Active"):
    w=world_at(49.5,-5.5,climatology=True,sky={"weather":"fine","visibility":"the horizon"},crewed={"cap":1}); w.submit("heave to"); p=destination(w.position,200.0,0.4*1852)
    nat="France" if kind=="prize" else "Britain"
    order(w,f'ship: a brig-sloop "Active" of {nat} at {p.lat_deg:.5f} N {-p.lon_deg:.5f} W, cruising off the Lizard, intent: cruise off the Lizard within 5 miles'); w.run(61); v=w.vessels.find("Active"); w.submit("hail the Active"); w.run(61)
    if kind=="ours": order(w,'ship "Active": under the orders of the ship')
    if kind=="over us": w.under_orders_of=v.id
    if kind=="prize":
        v.struck=True; v.position=destination(w.position,200.0,0.2*1852); w.run(61); t=w.submit("take possession of the Active"); w.run(3600)
        if "prize" not in str(getattr(v,'prize',None) or w.submit("the prizes").text).lower(): print('   prize?',t.text[:120])
    w.clock.tick+=14*3600; S.vessel_locker(v).lights=lamp; w.submit("go to the boat")
    def at():
        q=destination(w.position,200.0,nm*1852); v.position=q
        if v.crew is not None: v.crew._position=q
    for _ in range(3): at(); S.vessel_locker(v).lights=lamp; w.run(61)
    at(); look=w.own.lookout if hasattr(w.own,'lookout') else w.lookout
    e=w.submit(order_); d0=bd(w.position,v.position)[1]; out=('REFUSED ' if e.kind=='order.rejected' else 'DONE ')+e.text.split('): ',1)[-1][:95]
    extra=''
    if e.kind!='order.rejected':
        w.run(600); extra=f" | nearer by {round(d0-bd(w.position,v.position)[1])} m of {round(d0)} | data {({k:x for k,x in e.data.items() if k not in ('out','number','stroke')})}"[:230]
    return [s.seen_as for s in w.lookout.sightings if s.feature.modern==v.id],out+extra
for kind in ("ours","over us","prize","stranger"):
    for nm,lamp in ((0.8,"stern lantern"),(1.4,"stern lantern"),(2.8,"stern lantern"),(3.3,"stern lantern"),(1.4,"none")):
        try: print(kind,nm,lamp,*go(kind,nm,lamp),flush=True)
        except Exception as e: print(kind,nm,lamp,type(e).__name__,str(e)[:150],flush=True)
print("own ship",go("ours",1.4,"none","pull for the ship")[1])
