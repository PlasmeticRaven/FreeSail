# ruff: noqa
"""Two of our ships in company; signals made and read both ways. python night.py <miles,...> <night|day> <lantern|dark> [the signal's order ...] (cwd a tree)"""
import sys
from datetime import datetime
from freesail import units
from freesail.world.geo import destination, bearing_and_distance as bd
from tests.test_brains import put
from tests.test_known_truths import CUTTER, _sea_at
from freesail.world import signals as S
def sea(miles,when="night",nation="britain",name="Harpy",kind="brig-sloop",ship="data/ships/frigate-36.yaml",**k):
    w=_sea_at(49.5,-5.5,ship,datetime(1805,6,12,23 if when=="night" else 12,0),climatology=True,sky={"weather":"clear","visibility":"the horizon"},crewed={"cap":2,"range_nm":8},**k)
    o=destination(w.position,90.0,miles*units.NAUTICAL_MILE); v=put(w,kind,nation,{"lat_deg":o.lat_deg,"lon_deg":o.lon_deg},"bound for Falmouth",intent="bound for Falmouth",name=name); w.run(60); assert v.crew is not None; w.submit("heave to"); v.crew.submit("heave to"); return w,v,v.crew
KINDS=("signal","lookout.sighting","lookout.light")
def lines(log,n): return [(e.tick,e.kind,e.text[:170]) for e in list(log)[n:] if e.kind.startswith(("signal.","lookout.s","lookout.l"))]
if __name__=="__main__":
    orders=sys.argv[4:] or ["make the signal to tack"]
    for m in sys.argv[1].split(","):
        for way in ("we make it","she makes it"):
            w,v,c=sea(float(m),sys.argv[2])
            if sys.argv[3]=="lantern": print("   lantern:",w.submit("hoist the stern lantern").text[:70],"|",c.submit("hoist the stern lantern").kind)
            for g in ("beat to quarters","cast loose the guns") if "guns" in sys.argv[3:4] else (): w.submit(g); c.submit(g)
            w.run(120); maker,reader=(w,c) if way=="we make it" else (c,w); n=len(reader.log); m0=len(maker.log)
            print(f"== {m} nm {sys.argv[2]} {sys.argv[3]}, {way}; {bd(w.position,v.position)[1]/1852:.2f} nm; the reader sees",[(s.seen_as,s.feature.name[:20]) for s in reader.lookout.sightings if s.seen_as in("sail","light","sound")][:4])
            for o in orders: e=maker.submit(o); print("   maker:",e.kind,e.text[:170])
            w.run(600); print(*["     reader: "+str(x) for x in lines(reader.log,n)][:9],sep="\n"); print(*["     maker : "+str(x) for x in lines(maker.log,m0)][-4:],sep="\n",flush=True)
