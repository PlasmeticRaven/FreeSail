import sys; sys.path[:0]=['/KIT/p147/strait','/home/user/wt-kit/kit','/home/user/wt-strait','/home/user/wt-strait/tools']
import numpy as np, tif16, dempic, yaml, math
import crestnew as C, build_heights as BH
D='/KIT/dl/'
def rd(p):
    A,t,x=tif16.read(D+p); sx,sy=t[33550][0],t[33550][1]; X0,Y0=t[33922][3],t[33922][4]; h=0.5 if (1025 in t[34735] and t[34735][t[34735].index(1025)+3]==1) else 0.0
    def f(la,lo):
        r=(Y0-la)/sy-h; c=(lo-X0)/sx-h; i=np.floor(r).astype(int); j=np.floor(c).astype(int); u,v=r-i,c-j; return A[i,j]*(1-u)*(1-v)+A[i+1,j]*u*(1-v)+A[i,j+1]*(1-u)*v+A[i+1,j+1]*u*v
    return f
sr,aw=rd('srtm/N36W006.tif'),rd('aw3d/N036W006.tif')
w=[x for x in yaml.safe_load(open('/home/user/wt-strait/data/charts/works/strait.yaml'))['works'] if x.get('crest')][0]
la,lo=np.meshgrid(np.arange(130000,130160),np.arange(-19280,-19200),indexing='ij')  # arcsec
cos=math.cos(math.radians(36.12)); g=dempic.sample(la/3600,lo/3600)
S_=sr(la/3600,lo/3600)*429/406; A_=aw(la/3600,lo/3600)*429/406.
for fall in [(e,w_) for e in (1.5,2.,2.5,3.) for w_ in (.6,.7,.8,.9,1.)]:
    w['fall']=fall; n=BH.raise_crest(g,la,lo,w,cos)[0]; m=(S_>60)
    print(fall,'raised most',round(float((n-g).max())),'cells',int((n-g>.05).sum()),'| mean |new-srtm|',round(float(np.abs(n-S_)[m].mean()),1),'bias',round(float((n-S_)[m].mean()),1),'| to aw3d',round(float(np.abs(n-A_)[m].mean()),1),'| model',round(float(np.abs(g-S_)[m].mean()),1),round(float(np.abs(g-A_)[m].mean()),1),'max',round(float(n.max())))
w['fall']=(3.,1.); n=BH.raise_crest(g,la,lo,w,cos)[0]
for lat in (36.1455,36.1445,36.1430,36.1385,36.1290,36.1255,36.1242,36.1225):
    i=int(round(lat*3600))-130000; j=slice(28,62,2)
    print(lat); 
    for nm,G in (('model',g),('new  ',n),('srtm ',S_),('aw3d ',A_)): print('  ',nm,' '.join(f'{v:4.0f}' for v in G[i,j]))
