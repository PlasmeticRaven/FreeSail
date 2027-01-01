import sys,os,glob,math; S='SCRATCH'; os.chdir(S+'/b1'); sys.path.insert(0,os.getcwd())
from freesail.ship.loader import load_ship,load_spec
from freesail.world import ground as G
for f in sorted(glob.glob('data/ships/*.yaml')):
    if 'boat-' in f: continue
    s=load_ship(f); A=G.WATERPLANE_COEFFICIENT*G._length(s)*s.hull.spec.beam_m; g=.4*1025*9.81*A*.01/1000; B=[]
    for b in getattr(s.spec,'boats',None) or []:
        try: o=load_spec(b.file).oars; B.append((b.name,o.number,round(o.number*o.thrust_n)))
        except Exception as e: B.append((b.name,'-',0))
    tot=sum(x[2] for x in B); big=max([x[2] for x in B] or [0]); print(os.path.basename(f)[:-5],'L %.1f'%G._length(s),'draught %.2f'%G._draught(s),'waterplane',round(A),'tons an inch %.1f'%(A*1025*.0254/1016),'grip kN per cm, sand %.1f'%g,'displ t',round(s.hull.spec.displacement_kg/1000),'| boats',[x[1:] for x in B],'all N',tot,'largest boat lifts hold of mm %.2f'%(big/1000/g*10),'all mm %.2f'%(tot/1000/g*10))
