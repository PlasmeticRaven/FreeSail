import sys,json,math; sys.path.insert(0,".")
from freesail.world.chart import load_chart
from freesail.world.geo import bearing_and_distance as bd, destination as dp
from freesail.core.world import Position
c=load_chart("atlantic-east"); F=c.features
def go(p,*legs):
    p=F[p].position if isinstance(p,str) else Position(*p)
    for b,d in legs: p=dp(p,b,d)
    return p
P=[("malvins-shoal","ivica-castle",[(185,2778),(303.75,123)]),("espardell-shoal","espardell",[(270,1852)]),("mtahem","algiers-lantern",[(340,926)]),("algefna","algiers-lantern",[(213,850)]),("tevennec",(48.06972,-4.79333),[]),("ile-verte-shoal",(43.1632,5.6053),[]),("citadel-rock","ajaccio-citadel",[(180,417)]),("gata-rock","cape-de-gata",[(154,926)]),("grosa-losa","isla-grosa",[(45,1052)]),("la-lupiana","tres-forcas-farallon",[(39,84)]),("st-vincent-farallon","st-vincent-light",[(230,60)]),("la-olla","san-sebastian-light",[(292.5,463)]),("salamandre-bank",(36.84722,5.63778),[]),("la-tinosa","sancti-petri-castle",[(90,1235)]),("trafalgar-rocky-flat","cape-trafalgar",[(315,2778),(225,278)]),("marroquina","tarifa-island-tower",[(225,100)]),("tangier-point-reef","tangier-point",[(45,370)]),("torre-blanca-laja","torre-blanca",[(97,200)]),("escombrera-shoal","escombrera-island",[(275,490)]),("solanto-reefs","capo-zafferano",[(123.75,4167)]),("galita-dogs","galita",[(45,2400)]),("zafarines-rock","zafarine-middle-isle",[(5,278+250)]),("torre-bermeja-rock","torre-bermeja",[(202,926)]),("les-trois-grunes","cap-de-carteret",[(242,6945)]),("ricasoli-reef","fort-ricasoli",[(0,300)])]
for k,m,l in P:
    q=go(m,*l); g=F[k].position; b,d=bd(q,g)
    print(f"{k:24s} by source {q.lat_deg:.5f} {q.lon_deg:.5f}; game {g.lat_deg:.5f} {g.lon_deg:.5f}; {d:5.0f} m toward {b:3.0f}; tiles at source's {c.depth_at(q)}")
