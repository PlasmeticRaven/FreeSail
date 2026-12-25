import sys; sys.path.insert(0,"/scratch/p147/dart")
import dtrace as t; from dtrace import *
for ship in ("brig","frigate-36"):
    for out,wind in ((False,160.),(True,340.)):
        way=UP[::-1]+[(50.3345,-3.5490)] if out else [(50.3345,-3.5490)]+UP
        (la,lo),m=way[0],[P(*p) for p in way[1:]]; b0=bd(P(la,lo),m[0])[0]
        w=make_world(7,f"data/ships/{ship}.yaml",Scenario(start_time=datetime(1805,6,14,12,30),wind_from_deg=wind,wind_speed_kn=9.,gustiness=0.,variability=0.,ship_heading_deg=b0,ship_speed_kn=3.,position={"lat_deg":la,"lon_deg":lo},chart="atlantic-east",ports=["dartmouth"],nation="britain"))
        w.submit("set the topsails"); st=None; T=float(w.ship.hull.spec.draught_m); L=[]
        for k in range(600):
            while m and bd(w.position,m[0])[1]<120.: m.pop(0)
            if not m: break
            c=round(bd(w.position,m[0])[0])%360
            if c!=st: st=c; w.submit(f"steer {c:03d}")
            w.run(15); L.append((round(w.tide_height_m+w.chart.depth_at(w.position)-T,2),round(w.position.lat_deg,4),round(w.position.lon_deg,4)))
        print(ship,"out" if out else "in","least of all",min(L),"; north of 50.3400",min(x for x in L if x[1]>50.3400),"; of 50.3405",min(x for x in L if x[1]>50.3405))
