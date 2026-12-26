import sys,os,json,yaml,glob,subprocess; sys.path.insert(0,os.getcwd())
from freesail.world import regimes as R
from freesail.world.chart import load_chart; from freesail.world.ports import load_port,port_files; from freesail.world.tide import load_tide
from freesail.world.geo import Position as Q,bearing_and_distance as BD
from freesail.world.reckoning import ground_words
c=load_chart('atlantic-east'); t=load_tide()
H=[f for f in sorted(glob.glob('data/ships/*.yaml')) if 'sail_plan' in open(f).read() or True]
fig={}
for f in H:
    try: fig[os.path.basename(f)[:-5]]=R.figures_of_file(f)
    except Exception as e: pass
O={}
for k in sys.argv[2:]:
    p=load_port(port_files()[k],c); m=p.anchorage.position; r={}
    for h,f in fig.items():
        b=R.berth_for(c,t,m,f); r[h]='at' if R.floats_on_her_circle(c,t,m,f) else 'refused' if b is None else 'moved'
    O[k]=dict(pos=(m.lat_deg,m.lon_deg),fm=c.depth_at(m)/1.8288,figure=c.feature(p.anchorage.feature_id).depth_fathoms,berth=r,ground=c.bottom_near(m),lead=ground_words(c,m,c.depth_at(m)))
json.dump(O,open(sys.argv[1],'w')); print(len(fig),sorted(fig))
