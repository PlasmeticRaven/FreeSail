import sys,numpy as np,base64,random; sys.path[:0]=[".","tests"]
from freesail.api import viewer_coast as V
from freesail.world.chart import load_chart
from freesail.world.geo import Position,destination,bearing_and_distance
from freesail.world.regimes import tide_span
from freesail.world.tide import load_tide
ch=load_chart("channel-west"); T=load_tide(); rng=random.Random(4)
def at(own,p,tide,g):
    out={}
    br,di=bearing_and_distance(own,p); no,ea=di*np.cos(np.radians(br)),di*np.sin(np.radians(br))
    for ring in V.coast_from(ch,own.lat_deg,own.lon_deg,tide,9000.,0,g)["rings"]:
        N=ring["n"]; kd=np.frombuffer(base64.b64decode(ring["kinds"]),np.uint8).reshape(N,N); hh=np.frombuffer(base64.b64decode(ring["heights_dm"]),"<u2").reshape(N,N)
        i=int((no-ring["mid_m"][0]+ring["half_m"])//ring["cell_m"]); j=int((ea-ring["mid_m"][1]+ring["half_m"])//ring["cell_m"])
        if 0<=i<N and 0<=j<N and not kd[i,j]&0x80: out[ring["cell_m"]]=(int(kd[i,j]),hh[i,j]/10)
    return out
gs=[V.Ground(50.15,rng.uniform(0,400),rng.uniform(0,400)) for _ in range(12)]
twelve=[(50.15708,-5.01458),(50.20875,-5.03542),(50.22042,-5.02708),(50.23958,-5.01542),(50.36292,-4.12458),(50.36208,-4.11458)]
print(sys.argv[1],"twelve-type cells at the highest tide, the 100 m ring over the cell, 12 grids: drawn")
for la,lo in twelve:
    p=Position(la,lo); hi=tide_span(T,p)[1]; own=destination(p,200,3000.); print("  ",la,lo,sum(1 for g in gs if at(own,p,hi,g).get(100.0,(0,0))[0]), end="")
print()
if sys.argv[1]=="tip":
    print("the other cells: centre land on the chart, all under the highest tide, the 3-second height above it")
    for la,lo in ((50.09542,-5.15042),(50.09708,-5.15292),(50.09708,-5.14292)):
        p=Position(la,lo); hi=tide_span(T,p)[1]; lv=V._level_of(ch,3.0)
        print("  ",la,lo,"chart at the centre",ch.elevation_at(p),"highest tide %.2f"%hi, "the reader's own",ch.land_heights_window("1s",int((la+90)*3600),int((la+90)*3600)+1,int((lo+180)*3600),int((lo+180)*3600)+1).heights[0,0], "features near",[f.name for f in ch.features.values() if bearing_and_distance(p,f.position)[1]<900][:4])
        for d in(800.,3000.): own=destination(p,180,d); print("      from",d,"m at the highest tide:",[at(own,p,hi,g) for g in gs[:4]])
