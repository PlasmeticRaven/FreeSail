# what the lookout and the order book say of the rocks and castles, by day, from places in the approach
from base import *
for tag,p in (("a mile S E of the Range",(50.322,-3.530)),("off the Homestone, 3 cables E",(50.3275,-3.5555)),("in the entrance",(50.3375,-3.5605)),("the old rock's place",(50.3343,-3.5560)),("within the castles",(50.3425,-3.5642)),("the anchorage",(50.3503,-3.5744) if TREE=="new" else (50.3490,-3.5712))):
    w=world(ports=["dartmouth"],hour=11,wind=180.,pos=p,ship="merchant-brig",speed=0.,chart="atlantic-east"); w.run(120); L=w.lookout
    print("==",TREE,tag); 
    for q in ("the Blackstone","the Homestone","Dartmouth Castle","Kingswear Old Castle"):
        e=w.submit("take a bearing of "+q); f=w.chart.find_feature(q); br,di=bd(w.position,f.position)
        print("  ",q,"| true %.0f deg %.0f m"%(br,di),"|",e.kind,e.text[:170])
    print("   log:",[e.text[:110] for e in w.log if e.kind.startswith("lookout") and any(x in e.text for x in ("lackstone","omestone","astle"))][:6])
print([ (f.name,f.says) for f in w.chart.features.values() if f.id in ("the-homestone","the-blackstone-dartmouth","dartmouth-castle","kingswear-castle")])
b,h,c,k=(w.chart.features[i].position for i in ("the-blackstone-dartmouth","the-homestone","dartmouth-castle","kingswear-castle")); print("Homestone from the Blackstone: %.0f m = %.0f fathoms, bears %.0f"%(bd(b,h)[1],bd(b,h)[1]/1.8288,bd(b,h)[0]))
# castle open east of the Blackstone: how far east of the Homestone is the line at its latitude
br=bd(c,b)[0]; from freesail.world.geo import destination
for d in range(0,3000,10):
    q=destination(b,br,d)
    if q.lat_deg<=h.lat_deg: print("the line castle-Blackstone passes the Homestone's latitude %.0f m %s of it"%(bd(h,q)[1],"east" if q.lon_deg>h.lon_deg else "WEST")); break
