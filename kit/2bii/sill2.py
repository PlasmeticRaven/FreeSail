import numpy as np, sys, os
s0=open("/scratch/p147/2bii/sill.py").read(); exec(s0[:s0.index("P=[(")])
for hid,name,(la,lo),(ta,to) in (("falmouth-helford","the Truro river",(50.2220,-5.0200),(50.1600,-5.0330)),("falmouth-helford","the Percuil",(50.1590,-5.0022),(50.1600,-5.0330)),("brest-iroise","the Penfeld to the mooring",(48.38490,-4.49635),(48.3600,-4.4900))):
    for tag in("b2i","s4"):
        a=np.load(f"{B}{tag}/{hid}.npz"); z=a["el"]; f=lambda x,y:(int((x*3600-a["lat0"])*2),int((y*3600-a["lon0"])*2))
        i,j=f(la,lo); W=z[i-14:i+15,j-14:j+15]; k=np.unravel_index(np.nanargmin(W),W.shape); s=(i-14+k[0],j-14+k[1]); g=np.zeros(z.shape,bool); g[f(ta,to)]=True; h,p=sill(z,s,g)
        print(name,tag,"sill %+.1f m at %.4f N %.4f W"%(h,(a['lat0']+(p[0]+.5)*.5)/3600,(a['lon0']+(p[1]+.5)*.5)/3600))
