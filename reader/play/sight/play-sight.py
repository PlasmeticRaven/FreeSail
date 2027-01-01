"""Plays one game by orders and prints all it said and all that every ship saw. Reads and prints; run from a worktree's top.
   play-sight.py SCENARIO.yaml PLAY.txt [--sky 'sky,weather,visibility'] [--start ISO] [--save PATH]
A play's lines: 'tick N', or an order as the captain types it, or 'read NAME' for a reading, 'world: X' for the world's order."""
import sys,time,hashlib,argparse,yaml,tempfile,os; sys.path.insert(0,'.')
ap=argparse.ArgumentParser(); ap.add_argument('scenario'); ap.add_argument('play'); ap.add_argument('--sky'); ap.add_argument('--start'); ap.add_argument('--save'); a=ap.parse_args()
from freesail.world.scenarios import load_scenario, make_scenario_world, begin
from freesail.world import knowledge
d=yaml.safe_load(open(a.scenario))
if a.sky:
    k=a.sky.split(','); d.setdefault('weather',{})['sky']=dict(sky=k[0],weather=k[1],visibility=k[2])
if a.start: d['start']=a.start
f=tempfile.NamedTemporaryFile('w',suffix='.yaml',delete=False,dir='.'); yaml.safe_dump(d,f); f.close()
try: sf=load_scenario(f.name); w=make_scenario_world(sf); begin(w,sf)
finally: os.unlink(f.name)
n=0; eyes=hashlib.sha256(); looks=near=beyond=0; seenkinds={}
def flush():
    global n
    L=list(w.log)
    for e in L[n:]: print(f'{e.tick}|{e.severity.name}|{e.kind}|{e.text}|{sorted((e.data or {}).items(),key=str)}')
    n=len(L)
def minute():
    """what every ship of the sea sees, and the lookout's words"""
    global looks
    row=[w.clock.tick,str(w.daylight),getattr(w.conditions,'visibility_nm',None)]
    for v in list(w.vessels.vessels):
        if v.done: continue
        s=w.vessels.strangers_of(w,v,set()); looks+=len(s); row.append((v.id,[(x['id'],x['estimate_m'],x['known'],x['nation']) for x in s]))
    lk=w.lookout
    if lk is not None:
        row.append([(s.feature.id,s.seen_as,round(s.distance_m,3),s.feature.name) for s in lk.sightings])
        for s in lk.sightings: seenkinds[s.seen_as]=seenkinds.get(s.seen_as,0)+1
        for q in ('strangers','sail_in_sight','stranger_in_sight','in_sight'):
            try: row.append(repr(w.readings[q]))
            except Exception as e: row.append(type(e).__name__)
    b=repr(row).encode(); eyes.update(b); print('EYES',w.clock.tick,hashlib.sha256(b).hexdigest()[:12],row[1],row[2],looks)
t=time.process_time(); flush()
for l in open(a.play):
    l=l.split('#')[0].strip()
    if not l: continue
    if l.startswith('tick '):
        k=int(l[5:])
        while k>0:
            m=min(60,k); w.run(m); k-=m; flush(); minute()
    elif l.startswith('read '):
        try: print('READ',l[5:],repr(w.readings[l[5:]]))
        except Exception as e: print('READ',l[5:],type(e).__name__,e)
    else: e=w.world_order(l[7:],source=knowledge.OWNER_SOURCE) if l.startswith('world: ') else w.submit(l); print('>',l,'->',e.kind,'|',e.text); flush()
print('END tick',w.clock.tick,'log',len(w.log),'printed',n,'digest',w.log.digest(),'eyes',eyes.hexdigest(),'sails seen',looks,'of the lookout',seenkinds)
if a.save:
    from freesail.core import replay; replay.save_to_file(w,a.save)
print('cpu %.1f'%(time.process_time()-t),file=sys.stderr)
