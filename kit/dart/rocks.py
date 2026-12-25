exec(open("/scratch/p147/dart/places.py").read().split("for n,e,no in")[0])
def shore(la0,la1,lo0,lo1):
    out=[]
    for la in np.arange(la0,la1,.5/3600):
        lo=np.arange(lo0,lo1,.5/3600); z=np.asarray(m.at(np.full(len(lo),la*3600.),lo*3600.)); w=np.nonzero(z>1.5)[0]
        if len(w): out.append((round(float(lo[w[-1]]),5),round(float(la),5)))
    return out
print("Blackstone Point, the easternmost land 50.333-50.338:",max(shore(50.3335,50.3375,-3.572,-3.560)))
s=shore(50.3240,50.3330,-3.585,-3.562); print("Combe Point, the easternmost land 50.324-50.330:",max(x for x in s if x[1]<50.3300), [x for x in s][::12])
V=21.5
tip=max(shore(50.3335,50.3375,-3.572,-3.560)); T=P(tip[1],tip[0])
B=dest(T,(180-11.25-8.4-V)%360,185.2); print("the Blackstone, a cable S by E 3/4 E of the point: %.4f %.4f"%(B.lat_deg,B.lon_deg))
H=dest(B,(180+33.75-V)%360,4*185.2); print("the Homestone, 4 cables SW by S of it: %.4f %.4f"%(H.lat_deg,H.lon_deg))
K=P(50.34202,-3.55971); print("Kingswear Castle from the Homestone %.1f true, by compass %.1f (NE by N is 33.8); the Blackstone from the Homestone %.1f"%(bd(H,K)[0],bd(H,K)[0]+V,bd(H,B)[0]+V))
for w in ("wt-dart",):
    c=Chart("channel-mid",load_manifest(Path(f"/home/user/{w}/data/charts")),Path(f"/home/user/{w}/data/charts"))
    for n,p in (("Blackstone",B),("Homestone",H),("old Blackstone",P(50.3343,-3.5560)),("old Homestone",P(50.33293,-3.56062))): print(n,"chart depth",round(c.depth_at(p),1),"shore",round(c.nearest_shore(p).distance_m))
