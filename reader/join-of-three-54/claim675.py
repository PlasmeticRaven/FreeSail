# claim675.py TREE SEED N: ships under way at random inshore places; the course 675 names walked on the chart (own depth walk) and sailed two miles, beside the course ordered
import sys,os,math,random,re; S='SCRATCH'; t,seed,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); os.chdir(f'{S}/{t}'); sys.path.insert(0,os.getcwd())
from tests.test_ports import FRIGATE,events,world_at
from freesail.world.geo import destination
R=random.Random(seed); AREAS=[(50.10,50.19,-5.07,-4.95,('Ushant','Plymouth')),(50.28,50.35,-4.22,-4.08,('Ushant','Falmouth')),(48.28,48.37,-4.80,-4.55,('Ushant','Falmouth')),(49.94,50.05,-5.28,-5.10,('Falmouth','Ushant'))]
n=told=bad=0; res=[]
while n<N:
    a=R.choice(AREAS); la,lo=R.uniform(*a[:2]),R.uniform(*a[2:4]); wind=R.randrange(0,360,15); hd=(wind+R.choice([-1,1])*R.choice([70,90,120,150]))%360; place=R.choice(a[4])
    try: w=world_at({'lat_deg':la,'lon_deg':lo},ship=FRIGATE,heading=float(hd),speed=5.0,wind=float(wind))
    except Exception as e: continue
    need=w.ship.hull.spec.draught_m; d=w.chart.depth_at(w.position)
    if d is None or d<need+3: continue
    w.submit('set plain sail'); w.submit('trim sails'); w.run(700)
    if events(w,'ship.aground') or w.ship.dyn.u<1: continue
    n+=1; r=w.submit(f'shape a course for {place}'); wt=(r.data or {}).get('water')
    if not wt: continue
    told+=1; c=wt['course_deg']
    def walk(course,nm=1.5):
        td=w.navigation.tide_allowed(); k=float(td.get('knots') or 0); g=math.radians(td.get('toward_deg') or 0); o=[]
        for kn in ((3.,6.) if k>0 else (6.,)):
            e=kn*math.sin(math.radians(course))+k*math.sin(g); nn=kn*math.cos(math.radians(course))+k*math.cos(g); way=math.degrees(math.atan2(e,nn))%360
            for m in range(0,int(nm*1852),30):
                q=w.chart.depth_at(destination(w.position,way,m))
                if q is None or q<need: o.append((kn,m)); break
        return o or None
    hv=walk(c,1.45 if '2 miles' in r.text[r.text.find('She has water on it'):] else 0.7); sea=f"{la:.4f},{lo:.4f} wind {wind} hd {hd} for {place}"; ends=[]
    i=r.text.find('She has water on it'); said=r.text[i:i+175]; kept='full and by' in r.text
    for heed in(1,0):
        v=world_at({'lat_deg':la,'lon_deg':lo},ship=FRIGATE,heading=float(hd),speed=5.0,wind=float(wind)); v.submit('set plain sail'); v.submit('trim sails'); v.run(700); v.submit(f'shape a course for {place}')
        if heed: ans=v.submit(f'steer {c:.0f}')
        v.submit('standing order "trim on a shift": every 3 minutes, trim sails'); v.submit('trim sails'); p=v.position; s=0
        from freesail.world.geo import bearing_and_distance as bd
        while s<2400 and not events(v,'ship.aground') and bd(p,v.position)[1]<2*1852: v.run(20); s+=20
        g=events(v,'ship.aground'); ends.append(f'ASHORE {g[0].tick-700}' if g else f'afloat u{v.ship.dyn.u*1.944:.1f}')
    print('ROW',sea,'| walk',hv,'| heeded',ends[0],'| not',ends[1],'| kept',kept,'|',said,'|',ans.text[:110],flush=True)
print('asked',n,'told',told)
