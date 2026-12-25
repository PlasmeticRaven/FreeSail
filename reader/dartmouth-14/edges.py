# the edges of what changed: is there a step where the changed cells meet the unchanged, that was not there before? and do the tiles meet?
import numpy as np
S='OUT/'
for lv,s,w,c,hb in ((3,180832,-13120,.5,None),(2,179808,-15168,3,None)):
    A,B=np.load(S+f'A{lv}.npy'),np.load(S+f'B{lv}.npy'); d=A!=B; d&=~(np.isnan(A)&np.isnan(B)); n=512
    for ax,nm in ((0,'N-S'),(1,'E-W')):
        ga,gb=np.abs(np.diff(A,axis=ax)),np.abs(np.diff(B,axis=ax)); D=np.diff(d.astype(int),axis=ax)!=0
        print('level',lv,nm,'edges of change',D.sum(),'step across them before/now: median %.1f/%.1f 95%% %.1f/%.1f max %.1f/%.1f m'%(np.median(ga[D]),np.median(gb[D]),np.percentile(ga[D],95),np.percentile(gb[D],95),ga[D].max(),gb[D].max()),'| steps over 8 m where the sea is on both sides: before',int(((ga>8)&D&(np.minimum.reduce([-np.take(A,range(0,A.shape[ax]-1),ax),-np.take(A,range(1,A.shape[ax]),ax)])>0)).sum()),'now',int(((gb>8)&D&(np.minimum(-np.take(B,range(0,B.shape[ax]-1),ax),-np.take(B,range(1,B.shape[ax]),ax))>0)).sum()))
        k=np.arange(n-1,A.shape[ax]-1,n); seam=np.take(gb,k,ax); ch=np.take(d,k,ax)|np.take(d,k+1,ax); nx=np.nanmean(np.take(gb,k-2,ax)[ch]) if ch.any() else 0
        print('    at the seams of the tiles, changed cells',int(ch.sum()),'mean step at the seam %.2f, two cells inside %.2f'%(np.nanmean(seam[ch]) if ch.any() else 0,nx))
    # where: list big sea steps now at the edges, and patches of change far from river
    lat=lambda r:(s+(r+.5)*c)/3600; lon=lambda q:(w+(q+.5)*c)/3600
    from collections import Counter
    r,q=np.nonzero(d&(B>-0.01)&(A<-5)); C=Counter((round(lat(a),2),round(lon(b),2)) for a,b in zip(r,q)); print('   sea deeper than 5 m made land, by hundredth of a degree:',C.most_common(12))
    r,q=np.nonzero(d&(B<A-3)); C=Counter((round(lat(a),2),round(lon(b),2)) for a,b in zip(r,q)); print('   made deeper by 3 m or more:',C.most_common(12))
