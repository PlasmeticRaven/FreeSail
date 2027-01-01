"""round.py's chase, with a commonplace course: at every minute what the page is served of ships beside what the lookout has; a save made while she is shut in, opened by the three roads and run on beside the first. drawn.py K OUT"""
import sys,json; exec(open(sys.argv[1]+'/scene.py').read()); O=sys.argv[2]; from freesail.world import knowledge; from freesail.api import viewer_ships as VS
her=dict(id='renard',description='merchant brig',name='Renard',nation='france',position='49 57.0 N 5 11.0 W',goal='bound for 50 02.5 N 5 03.5 W',colours='shown')
w=game('49 56.3 N 5 13.5 W',heading=90,speed=5,ships=[her],orders=['make sail']); v=w.vessels.find('Renard'); last=None; odd=0; saved=None; way=[Position(49.938,-5.19),Position(49.955,-5.12),Position(50.02,-5.05)]; leg=0
def served(x): return [d for d in VS.ships(x)]
def end(x): h=x.players; return [(e.tick,e.kind,e.text) for e in h.log if not e.kind.startswith(('hull.','driver','save','load'))],round(h.position.lat_deg,9),round(h.position.lon_deg,9)
steers=[]
def minute(x,k):
    global leg
    if k%5==0:
        if len(steers)<=k//5:
            b,d=bearing_and_distance(x.position,way[leg])
            if d<700 and leg<len(way)-1: leg+=1; b,d=bearing_and_distance(x.position,way[leg])
            b=b if abs(b)>6.4 else math.degrees(b); steers.append(f'steer {b%360:.0f}')
        x.submit(steers[k//5])
    x.run(60)
for k in range(130):
    minute(w,k); r=has(w,v); s=seen(w).get('renard'); d=served(w); n=len(d)
    if n!=(1 if s else 0): odd+=1
    if r!=last: print(f'{w.clock.ship_time:%H:%M} rule {r}; lookout {s}; served {n}', json.dumps(d[0],default=str)[:700] if n else ''); 
    if r!=last and r in('topsails','shut in','whole'): replay.save_to_file(w,f'{O}/drawn-{k}-{r.replace(" ","")}.json'); 
    if r=='shut in' and saved is None and last=='shut in': saved=k; replay.save_to_file(w,f'{O}/mid.json')
    last=r
print('minutes where what is served is not what is seen:',odd); A=end(w)
for road in ('checkpoint',replay.BY_TRANSCRIPT,replay.BY_ACTS):
    if road=='checkpoint': x,rep=replay.load_report(f'{O}/mid.json',ship_factory); print('  how',rep.how)
    else: x=replay.replay(json.load(open(f'{O}/mid.json')),ship_factory,road=road)
    for k in range(saved+1,130): minute(x,k)
    B=end(x); print('opened by',road,'| the same log and place',A[1:]==B[1:],[a for a in A[0] if a[0]>saved*60]==[b for b in B[0] if b[0]>saved*60], [t for t in B[0] if 'land' in t[2] and t[0]>saved*60 and 'rig' in t[2]][:4])
