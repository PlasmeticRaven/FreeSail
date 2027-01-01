"""V68: the Lizard's lights with the land before them: by day, in the dark, under a moon; and what the lookout says."""
from shot import *
T=CH.features["lizard-lights"].position
for tag,p in (("far",Position(49.9737,-5.1624)),("near",Position(49.9662,-5.2230))):
    for name,when in (("day",datetime(1805,6,14,11,0)),("dark",datetime(1805,6,27,23,30)),("moon",datetime(1805,6,12,23,30))):
        w=world(p,when,"channel-west"); w.run(61); v=ids(w).get("lizard-lights"); print(tag,name,w.daylight,"moon",w.lookout.moonlit,"served",v and (v.body,v.burning),[ (x.feature.id,x.seen_as,round(x.distance_m/1852,1)) for x in w.lookout.sightings if "lizard" in x.feature.id],[e.text for e in w.log if "izard" in e.text][:2])
        shot(w,f"liz-{tag}-{name}",T,"low")
