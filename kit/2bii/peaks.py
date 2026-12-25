import numpy as np, math
B="/scratch/p147/2bii/s4/"
def near(hid,la,lo,r):
    a=np.load(B+hid+".npz"); h=np.nan_to_num(a["h"],nan=-9); i,j=int((la*3600-float(a["lat0"]))*2),int((lo*3600-float(a["lon0"]))*2)
    if not(0<=i<h.shape[0] and 0<=j<h.shape[1]): return "outside"
    kx=math.cos(math.radians(la)); m=int(r/15.4); yy,xx=np.mgrid[-m:m+1,-int(m/kx):int(m/kx)+1]; I,J=np.clip(i+yy,0,h.shape[0]-1),np.clip(j+xx,0,h.shape[1]-1); w=np.where(np.hypot(yy*15.4,xx*15.4*kx)<=r,h[I,J],-9); k=np.unravel_index(w.argmax(),w.shape)
    return "here %.1f; highest within %d m: %.1f at %.4f N %.4f W"%(h[i,j],r,w.max(),(float(a["lat0"])+(I[k]+.5)*.5)/3600,-(float(a["lon0"])+(J[k]+.5)*.5)/3600)
for n,hid,la,lo,r in (("mewstone","plymouth-cawsand",50.3072,-4.1068,200),("mount batten","plymouth-cawsand",50.3590,-4.1290,150),("round island","scilly",49.9784,-6.3224,150),("st martins","scilly",49.9640,-6.2870,500),("daymark","scilly",49.9666,-6.2660,150),("star castle","scilly",49.9153,-6.3206,60),("pendennis","falmouth-helford",50.1472,-5.0468,80),("gull rock","falmouth-helford",50.2005,-4.9010,300)): print(n,near(hid,la,lo,r))
