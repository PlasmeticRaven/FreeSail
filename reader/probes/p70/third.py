"""V69: a third place (the South Foreland from the Downs and from under the cliff), dark, twilight and moon; a light within the drawn land by dark with land before it and without; what a light is served with; the day's marks beside the package's first hash by what is served."""
from shot import *; import json
def go(tag,p,fid,whens=(("dark",datetime(1805,6,27,23,30)),("dusk",datetime(1805,6,27,20,40)),("moon",datetime(1805,6,12,23,30)))):
    for n,when in whens:
        w=world(p,when); w.run(61); v=ids(w).get(fid); s=served(w); L=[m for m in s.get("marks",[]) if "lights" in m]
        print(tag,n,w.daylight,"moon",w.lookout.moonlit,f"{bearing_and_distance(p,CH.features[fid].position)[1]/1852:.2f} nm served",v and (v.body,v.burning),[(m["at"],m["lights"]) for m in L][:3],flush=True); shot(w,f"{tag}-{n}",CH.features[fid].position,"low")
go("foreland",off("south-foreland-lower-light",60,1.8),"south-foreland-lower-light")
go("eddy",off("eddystone",200,0.8),"eddystone",(("dark",datetime(1805,6,27,23,30)),("moon",datetime(1805,6,12,23,30))))
go("eddy4",off("eddystone",200,2.5),"eddystone",(("dark",datetime(1805,6,27,23,30)),("moon",datetime(1805,6,12,23,30))))
