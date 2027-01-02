"""A frigate (and another ship) through a tack and a wear, twenty minutes and more: every ship's log by its lines, the place to the last digit, the ticks' pace, a save in the middle of the wear opened by three roads. wake.py DIR SCENARIO|ship:NAME SAVES(0|1)"""
import sys,json,time,hashlib,pathlib,os,tempfile,re; sys.path.insert(0,'.')
from freesail.world.scenarios import load_scenario,make_scenario_world,begin; from freesail.core import replay; from freesail.api.session import ship_factory
O=pathlib.Path(sys.argv[1]); O.mkdir(parents=True,exist_ok=True); what=sys.argv[2]; n=what.replace(':','-'); t=open('data/scenarios/blockade.yaml').read()
if what.startswith('ship:'): t=re.sub(r'data/ships/[\w-]+\.yaml',f'data/ships/{what[5:]}.yaml',t,count=1)
f=tempfile.NamedTemporaryFile('w',suffix='.yaml',delete=False,dir='.'); f.write(t); f.close(); sf=load_scenario(f.name); w=make_scenario_world(sf); begin(w,sf); os.unlink(f.name)
def sig(w): return dict(tick=w.clock.tick,at=repr((w.ship_x,w.ship_y,w.ship.dyn.heading,w.ship.dyn.u)),logs={k:[len(h.log),hashlib.sha1(str([(e.tick,e.severity.name,e.kind,e.text,str(e.data)) for e in h.log]).encode()).hexdigest()[:14]] for k,h in sorted(w.hulls.items())},vessels=hashlib.sha1(repr([(v.id,repr(v.position)) for v in w.sea_vessels.vessels]).encode()).hexdigest()[:10])
spent=0
def run(w,s):
    global spent; a=time.process_time(); w.run(s); spent+=time.process_time()-a
PLAY=[('set plain sail',300),('keep her full and by',300),('put her about',600),('wear ship',90),('SAVE',0),('',600),('steer south',300)]
out=[]; saved=None
def on(w,i):
    for o,s in PLAY[i:]:
        if o and o!='SAVE': e=w.submit(o); print('  ',w.clock.tick,o,'->',e.kind,e.text[:90])
        run(w,s)
for i,(o,s) in enumerate(PLAY):
    if o=='SAVE':
        print('   in hand',[x.evo.id for x in w.ship.extra['evolutions'].instances]); a=sig(w)
        if sys.argv[3]=='1': saved=(O/f'{n}.json',i,a); q=replay.trial_copy(w,raising=True); replay.save_and_say(w,saved[0])
        continue
    if o: e=w.submit(o); print('  ',w.clock.tick,o,'->',e.kind,e.text[:90])
    run(w,s)
E=sig(w); print('SHIP',w.ship.spec.source,'others',[v.name for v in w.sea_vessels.vessels][:8]); print('MID',a); print('END',E); print('PACE',round(w.clock.tick/spent),'ticks a second of cpu',flush=True)
if saved:
    for r in ('checkpoint',replay.BY_TRANSCRIPT,replay.BY_ACTS):
        x=replay.load_report(saved[0],ship_factory)[0] if r=='checkpoint' else replay.replay(json.load(open(saved[0])),ship_factory,road=r); s=sig(x)==saved[2]; on(x,saved[1]+1); print('SAVED in the wear, by',r,'same at the save',s,'same at the end',sig(x)==E,flush=True)
