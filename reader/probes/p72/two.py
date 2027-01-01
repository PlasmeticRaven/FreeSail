"""V71: a Frenchman and a Dane, both brigs, the Frenchman (or the Dane) shut in behind the Lizard: what each order to the guns does, and by what words the one in sight is still had; then she opens. from a tree's root."""
import sys; sys.path[:0]=["."]
from datetime import datetime
from freesail.orders.gunnery import _mark
from freesail.world.geo import Position
from freesail.world.ships import vessel_from_spec
from freesail.orders import sails as OS
from tests.test_known_truths import _sea_at
def go(hide,a=("france",),b=("denmark",)):
    w=_sea_at(49.97,-5.24,"data/ships/frigate-36.yaml",datetime(1805,6,12,10,0),climatology=True); ships={}
    for name,nation,lat,lon in (("Marie",a[0],49.955,-5.22),("Other",b[0],49.95,-5.25)):
        w.vessels.serial+=1; ships[name]=w.vessels.add(vessel_from_spec(w,{"description":"merchant brig","name":name,"nation":nation,"position":Position(lat,lon),"goal":"bound for Falmouth"},w.vessels.serial))
    def look(): w.clock.tick+=60; w.lookout.look(w)
    look(); inv={v.id:k for k,v in ships.items()}
    def ask(words):
        try: i,n=_mark(w.ship,words); return f"LAID ON {inv.get(i,i)} ({n[:60]})"
        except Exception as e: return f"refused: {str(e)[:170]}"
    print(f"== {a[0]} and {b[0]}; both in sight"); print("   ",ask("the brig"))
    ships[hide].position=Position(49.97,-5.17); look(); other=[i for i in w.lookout.strangers(w,0.0)["items"]]
    print("  shut in:",w.lookout.shut_in_words(w),"| left:",[i["words"][:90] for i in other])
    for o in ("the brig","her","the merchant brig",f"the {other[0]['words'].split(',')[0].replace('a ','',1)}" if other else "x","the nearer brig","the brig bearing S","the Danish brig","the French brig"): print(f"    {o[:52]:54s}",ask(o),flush=True)
    print("    by submit:",w.submit("lay her aboard: the brig").text[:190])
    ships[hide].position=Position(49.955,-5.22); look(); look(); print("  open again:",ask("the brig"),"|",ask("her"))
go("Marie"); go("Other"); go("Marie",("france",),("france",)); go("Marie",("france",),("britain",))
