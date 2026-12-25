"""The way's line: the river's middle thinned, with a sounding laid on it at its metres from the start."""
import numpy as np, math
L=np.load("/scratch/p147/dart/mid.npy")
k=111320*math.cos(math.radians(50.36)); xy=np.c_[(L[:,1]+3.57)*k,(L[:,0]-50.35)*111200]
# smooth the grid's steps: a running mean over some 150 m, the ends held
n=9; pad=np.r_[np.repeat(xy[:1],n,0),xy,np.repeat(xy[-1:],n,0)]; sm=np.array([pad[i:i+2*n+1].mean(0) for i in range(len(xy))]); sm[0],sm[-1]=xy[0],xy[-1]
s=np.r_[0,np.cumsum(np.hypot(*np.diff(sm,axis=0).T))]; print("length",round(s[-1]))
S=[(0,5),(350,7),(700,13),(1200,12),(1450,12),(1832,15),(1960,20),(2030,10),(2120,7),(2350,3),(2730,5),(3060,6),(3400,8),(3950,8),(4350,7),(4750,7),(5100,8),(5400,9),(5700,10),(5950,12),(6150,10),(6400,7),(round(s[-1]),5)]
at=lambda d:(np.interp(d,s,sm[:,0]),np.interp(d,s,sm[:,1]))
def thin(i,j,tol=8):
    a,b=sm[i],sm[j]; h=math.dist(a,b) or 1; e=[abs((b[0]-a[0])*(a[1]-q[1])-(a[0]-q[0])*(b[1]-a[1]))/h for q in sm[i:j+1]]; t=int(np.argmax(e))
    return [] if e[t]<tol else thin(i,i+t,tol)+[i+t]+thin(i+t,j,tol)
pts=[(d,v,at(d)) for d,v in S]; cut=[int(np.argmin(abs(s-d))) for d,_ in S]
for i,j in zip(cut,cut[1:]): pts+=[(s[q],None,tuple(sm[q])) for q in thin(i,j)]
pts.sort(key=lambda p:p[0])
for d,v,(x,y) in pts: print(f"      - [{50.35+y/111200:.5f}, {-3.57+x/k:.5f}{'' if v is None else ', '+str(v)}]   # {d:.0f} m")
