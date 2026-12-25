import sys; sys.path[:0]=[".","tests"]
from freesail import units
from freesail.world.geo import destination
from tests.test_brains import put
KINDS=["frigate","brig-sloop","cutter","frigate","seventy-four","brig-sloop","frigate","cutter","frigate","brig-sloop","seventy-four","frigate"]
def fleet(w,n,first=0.25,step=0.12,cap=None,where="the Lizard"):
    if cap is not None: w.crewed_settings={"cap":cap}
    out=[]
    for i in range(n):
        off=destination(w.position,(37.0*i+20)%360,(first+step*i)*units.NAUTICAL_MILE)
        out.append(put(w,KINDS[i%12],"britain",{"lat_deg":off.lat_deg,"lon_deg":off.lon_deg},"cruising off %s within 10 miles"%where,intent="keep the station off %s within 10 miles"%where,colours="shown",name="Ship%c"%(65+i)))
    return out
