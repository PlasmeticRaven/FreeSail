"""V68: ordinary places by night with a hill before a light: Mount's Bay, Falmouth and St Mary's; the picture, and the lookout's word."""
from shot import *; from behind import line
for tag,p,fid in (("mounts-bay",Position(50.085,-5.50),"longships-light"),("mounts-bay-liz",Position(50.085,-5.50),"lizard-lights"),("carrick",Position(50.155,-5.035),"lizard-lights"),("falmouth-bay",Position(50.125,-5.06),"lizard-lights"),("st-marys",Position(49.921,-6.315),"st-agnes-light")):
    f=CH.features[fid]; br,d=bearing_and_distance(p,f.position); N,E=d*math.cos(math.radians(br)),d*math.sin(math.radians(br))
    dy=world(p,datetime(1805,6,14,11,0),"channel-west"); s=served(dy); over=line(s["rings"],N,E,f.height,dy.lookout.height_of_eye_m)
    w=world(p,datetime(1805,6,27,23,30),"channel-west"); w.run(61); v=ids(w).get(fid)
    print(tag,f"{d/1852:.1f} miles; land over the line from aloft {over:.0f} m; by night served",v and (v.body,v.burning),"lookout",[(x.seen_as) for x in w.lookout.sightings if x.feature.id==fid],[t for t in [w.submit("what is in sight").text[:200]]],flush=True)
    if v and over>0: shot(w,f"{tag}-dark",f.position); shot(dy,f"{tag}-day",f.position)
