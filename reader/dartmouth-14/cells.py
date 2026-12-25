# cells changed between two charts, by the game's own tile reader: how much, where, and the step at the edge of the change
import sys,os,glob
S='TREES'; sys.path.insert(0,S+'/s14')
import numpy as np
from pathlib import Path
from freesail.world.chart import Tile
def grid(t,lv,harb=None):
    T={}
    for f in glob.glob(f'{S}/{t}/data/charts/tiles/{lv}/*.npz'):
        n=os.path.basename(f)[:-4]; s,w=map(int,n.split('_'))
        if lv==3 and not(180832<=s<=181600 and -13120<=w<=-12608): continue
        if lv==2 and not(179808<=s<=182880 and -15168<=w<=-10560): continue
        T[(s,w)]=Tile.load(Path(f))
    ss=sorted({k[0] for k in T}); ws=sorted({k[1] for k in T}); any_=next(iter(T.values())); n=any_.cells; c=any_.cell_sec
    G=np.full((len(ss)*n,len(ws)*n),np.nan)
    for (s,w),x in T.items():
        r=int(round((s-ss[0])/c)); q=int(round((w-ws[0])/c)); e=x.elevation.astype(float); e[x.elevation==x.nodata]=np.nan; G[r:r+n,q:q+n]=e*x.unit_m
    return G,ss[0],ws[0],c
for lv in (3,2):
    A,s,w,c=grid('b14',lv); B,_,_,_=grid('s14',lv); d=(A!=B)&~(np.isnan(A)&np.isnan(B)); r,q=np.nonzero(d); D=B-A
    print('LEVEL',lv,'grid',A.shape,'cell',c,'changed',d.sum(),'box %.4f..%.4f N %.4f..%.4f'%((s+r.min()*c)/3600,(s+r.max()*c)/3600,(w+q.min()*c)/3600,(w+q.max()*c)/3600))
    print('   sea made land',((A<0)&(B>0))[d].sum(),'land made sea',((A>0)&(B<0))[d].sum(),'sea deeper',((A<0)&(B<A)).sum(),'sea shoaler still sea',((B<0)&(B>A)).sum(),'land raised',((A>0)&(B>A)).sum(),'land lowered still land',((B>0)&(B<A)).sum())
    lat=(s+(r+.5)*c)/3600; lon=(w+(q+.5)*c)/3600
    for nm,m in (('the Dart and mouth',(lat<50.395)&(lon<-3.545)),('Froward to Berry',(lat<50.395)&(lon>=-3.545)),('Torbay',lat>=50.395)):
        if m.any(): x=A[r[m],q[m]]; y=B[r[m],q[m]]; print('   ',nm,m.sum(),'before %.1f..%.1f now %.1f..%.1f'%(x.min(),x.max(),y.min(),y.max()),'| cells made shoaler by >2 m that were below 5 m deep:',int(((x<-5)&(y>x+2)).sum()))
    np.save(f'{S}/out14/A{lv}.npy',A); np.save(f'{S}/out14/B{lv}.npy',B); print('   origin',s,w)
