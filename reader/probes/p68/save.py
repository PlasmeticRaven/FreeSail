"""V67: a chase round the Lizard saved while she is shut in, opened by both roads, and what is asked then and when she opens; the page's snapshot too. from a tree's root; L = player B's land scenes."""
import sys,json,shutil; from pathlib import Path; L=sys.argv[1]; exec(open(L+'/scene.py').read())
from freesail.api import queries
her=dict(id='renard',description='merchant brig',name='Renard',nation='france',position='49 57.6 N 5 15.0 W',goal='bound for 49 56.6 N 5 11.0 W',colours='shown')
w=game('50 00.3 N 5 17.0 W',heading=165,speed=6,ships=[her],orders=['make sail']); w.run(120); say(w,'give chase'); v=w.vessels.find('Renard'); turned=False
def steer(x):
    x.submit('steer 150')
def snap(x): s=json.loads(json.dumps(queries.snapshot(x),default=str)); return s
def logs(x): return [(e.tick,e.kind,e.text) for e in x.log]
way=[Position(49.938,-5.235),Position(49.935,-5.17),Position(49.955,-5.12),Position(50.02,-5.05)]; leg=0
for k in range(170):
    if not turned and v.position.lon_deg>-5.19: w.world_order('ship "Renard": bound for 50 02.5 N 5 03.5 W'); turned=True
    if k%5==0:
        b,q=bearing_and_distance(w.position,way[leg])
        if q<700 and leg<3: leg+=1; b,q=bearing_and_distance(w.position,way[leg])
        b=b if abs(b)>6.4 else math.degrees(b); w.submit(f'steer {b%360:.0f}')
    w.run(60)
    if w.lookout._shut_in: break
print('shut in at',w.clock.ship_time.strftime('%H:%M'),w.lookout.shut_in_words(w),[e.text[:150] for e in w.log if 'land' in e.text][-3:])
w.run(120); d=Path(tempfile.mkdtemp()); replay.save_to_file(w,d/'s.json'); j=d/'j'; j.mkdir(); shutil.copy(d/'s.json',j)
S=snap(w); print('served ships',[x.get('range_m') for x in S.get('ships') or []],'strangers',S.get('strangers'))
gs=[('played',w)]
for p in (d/'s.json',j/'s.json'):
    g,r=replay.load_report(p,ship_factory); gs.append((r.how,g)); print(r.how,logs(g)==logs(w),snap(g)==S,g.lookout.shut_in_words(g)==w.lookout.shut_in_words(w),[x[:120] for x in r.words if 'no checkpoint' not in x],flush=True)
for o in ('the strangers','give chase','the bearing of the brig','engage her','hail the brig'): T=[g.submit(o).text[:200] for _,g in gs]; print('  ',o,'|',T[0],'|',len(set(T))==1)
for _,g in gs:
    for k in range(40): g.run(60)
print('forty minutes on',[logs(g)==logs(w) for _,g in gs],*[(e.tick,e.kind,e.text[:140]) for e in w.log if e.kind.startswith('lookout') and ('brig' in e.text or 'sail' in e.text)][-6:],sep='\n   ')
