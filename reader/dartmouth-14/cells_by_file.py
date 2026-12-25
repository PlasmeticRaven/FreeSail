# where the two charts differ, cell by cell: tiles and heights; reads and prints only
import numpy as np,sys,os,math
A,B=sys.argv[1:3]
def ll(z,r,c): 
    cs=float(z['cell_sec']) if 'cell_sec' in z.files else float(z['step_sec']); off=float(z['offset']) if 'offset' in z.files else 0.5
    return (int(z['south_sec'])+(r+off)*cs)/3600,(int(z['west_sec'])+(c+off)*cs)/3600
def names(d): return [os.path.join(p,f) for p,_,fs in os.walk(d) for f in fs if f.endswith('.npz')]
print('A box each: rows/cols of cells changed')
for sub in ('tiles','heights'):
    for f in sorted(names(f'{B}/data/charts/{sub}')):
        g=f.replace(B,A,1)
        if open(f,'rb').read()==open(g,'rb').read(): continue
        a,b=np.load(g),np.load(f); k='elevation' if sub=='tiles' else 'heights_dm'
        x,y=a[k].astype(int),b[k].astype(int)
        if sub=='tiles':
            u=float(a['unit_m'])
            def un(z):
                e=z['elevation']; return e
            # decode through the game's own reader below; here raw values
        d=x!=y; ov=(a['overridden']!=b['overridden']).sum() if 'overridden' in a.files else 0
        di=(a['dist']!=b['dist']).sum() if 'dist' in a.files else 0
        if d.any():
            r,c=np.nonzero(d); s=ll(b,r.min(),c.min()); n=ll(b,r.max(),c.max())
            print(sub,f.split('/')[-2],f.split('/')[-1],'raw',int(d.sum()),'over',int(ov),'dist',int(di),'box %.4f..%.4f N %.4f..%.4f'%(s[0],n[0],s[1],n[1]),'pred',int(a['predictor']) if 'predictor' in a.files else '')
        else: print(sub,f.split('/')[-1],'values the same; dist',int(di),'over',int(ov))
