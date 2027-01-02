"""V82: a consort of ours by night, her lantern showing, at a few cables and at two miles: each order a squadron gives her by name, in a fresh world, the answer and what was done. From a tree's root."""
import sys,time; sys.path[:0]=[".","tests"]
from tests.test_crews import world_at
from tests.test_own_company import order
from freesail.world.geo import destination
from freesail.world import signals as S
import math
LAMP=sys.argv[1] if len(sys.argv)>1 else "stern lantern"
def world(nm,brg=200.0,lamp=LAMP,boat=False):
    w=world_at(49.5,-5.5,climatology=True,sky={"weather":"fine","visibility":"the horizon"},crewed={"cap":1})
    w.submit("heave to"); p=destination(w.position,brg,0.4*1852)
    order(w,f'ship: a brig-sloop "Active" of Britain at {p.lat_deg:.5f} N {-p.lon_deg:.5f} W, cruising off the Lizard, intent: cruise off the Lizard within 5 miles')
    order(w,'ship "Active": under the orders of the ship'); w.run(61)
    v=w.vessels.find("Active"); w.submit("hail the Active"); w.run(61)
    w.clock.tick+=14*3600
    def at():
        q=destination(w.position,brg,nm*1852); v.position=q
        if v.crew is not None: v.crew._position=q
    S.vessel_locker(v).lights=lamp
    if boat: w.submit("go to the boat")
    for _ in range(3): at(); w.run(61)
    at(); return w,v,at
if __name__=="__main__":
    O=["hail the Active","hail the Active: make more sail","send the boat to the Active","send the boat to the Active with the boatswain","send the boat to the Active for two hands","transfer two hands to the Active","make the signal to the Active to close","make the signal to close","make the signal to make sail","make the signal to the Active to make sail","make the signal to heave to","make the private signal to the Active","make the signal for the captain of the Active to come aboard","order the Active to close","keep station two cables astern of the Active","keep station on the Active","steer for the Active","chase the Active","close the Active","send a message to the Active: join me","write to the captain of the Active: join me","say to the Active: join me","take possession of the Active","the squadron","the bearing of the Active","the company","the signals","rendezvous with the Active","speak the Active","look at the Active","what ships are in company"]
    for nm in (0.3,2.0):
        w,v,at=world(nm); print("=====",nm,w.daylight,[(s.seen_as) for s in w.lookout.sightings if s.feature.modern==v.id],"|",w.submit("what is in sight").text[:110],flush=True)
        for o in O:
            at(); n=len(list(w.log)); e=w.submit(o); at(); w.run(61); at(); w.run(61)
            more=[x.text[:110] for x in list(w.log)[n:] if x.text!=e.text and ("Active" in x.text or "boat" in x.text.lower() or "signal" in x.text.lower())][:3]
            print(f"{o} | {'REFUSED' if e.kind=='order.rejected' else 'DONE'} | {e.text.split('): ',1)[-1][:170]} | {more}",flush=True)
            if e.kind!="order.rejected" and any(k in o for k in("boat","transfer","station","chase","steer")): w,v,at=world(nm)
