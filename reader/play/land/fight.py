"""A frigate fights a French brig-sloop: by day, at dusk, by night, in thick weather. When does she strike in truth, when is our deck told, who was fired on in between, what each ship who saw us fire makes of it. fight.py K HOUR VIS CABLES [false] [save]"""
import sys; SEED=next((a[1:] for a in sys.argv[5:] if a[0]=='s' and a[1:].isdigit()),'7'); exec(open(sys.argv[1]+'/scene.py').read().replace('seed=7','seed='+SEED))
from freesail.world.geo import destination
hour,vis,cab=sys.argv[2],sys.argv[3].replace('-',' '),float(sys.argv[4]); false='false' in sys.argv
at=Position(49.60,-5.30); e=destination(at,150.0,cab*185.2); n=destination(at,90.0,1.6*1852); m=destination(at,20.0,5.0*1852)
P=lambda p: dict(lat_deg=round(p.lat_deg,6),lon_deg=round(p.lon_deg,6))
ships=[dict(id='renard',description='cutter' if 'cutter' in sys.argv else 'brig-sloop',name='Renard',nation='france',position=P(e),course_deg=110,speed_kn=4,goal='bound for 49 20 N 4 00 W',intent='passage to 49 20 N 4 00 W',colours='shown'),
 dict(id='near',description='merchant brig',name='Dane',nation='denmark',position=P(n),goal='bound for 49 10 N 5 20 W',free_intent='stand to the southward',colours='shown'),dict(id='far',description='merchant brig',name='Yankee',nation='united-states',position=P(m),goal='bound for 49 10 N 5 20 W',free_intent='stand to the southward',colours='shown')]
w=game(f'{at.lat_deg*1:.0f} N 5 W' if 0 else P(at),heading=110,speed=5,start=f'1805-06-12T{hour}',ships=ships,vis=vis,ship='data/ships/seventy-four.yaml' if '74' in sys.argv else 'data/ships/frigate-36.yaml',orders=['set plain sail'],cap=4); L=Log(w); sq=w.vessels.get('renard')
if false: say(w,'hoist French colours')
for o in ('beat to quarters','cast loose the guns','steer 110','the strangers'): say(w,o)
w.run(400); tgt=w.lookout.sail_word(sq) if hasattr(w.lookout,'sail_word') else 'brig'
for o in ('load with round shot','engage her on both sides','fire as they bear','steer for the brig'): say(w,o)
struck=told=None; fired_after=0; rows=[]; saved=None
def rounds(w): return sum(1 for x in w.log if 'shot at' in x.text)
for k in range(90 if 'cutter' in sys.argv else 150):
    w.run(60)
    if k%6==5: w.submit('give chase to the brig') if w.lookout.sightings and not sq.struck else None
    if k%10==0 or (sq.struck and struck is None): rows.append((f'{w.clock.ship_time:%H:%M}',w.daylight,round(nm(w.position,sq.position),2),has(w,sq),'struck' if sq.struck else '',rounds(w)))
    if sq.struck and struck is None:
        struck=w.clock.tick; print('SHE STRUCK in truth',struck,f'{w.clock.ship_time:%H:%M:%S}','we have her',has(w,sq),round(nm(w.position,sq.position),2))
        if 'save' in sys.argv: saved=('/tmp/claude-0/s/844017601523/scratchpad/w5/'+f'fight-{hour[:2]}-{vis[:3].strip()}-{SEED}-{len(sys.argv)}-{os.path.basename(os.getcwd())}.json'); replay.save_and_say(w,saved); ref=w.clock.tick
    if told is None and any(x.kind=='action.enemy_struck' for x in w.log): told=next(x.tick for x in w.log if x.kind=='action.enemy_struck'); break
if struck and not told:
    print('   struck and not told; the guns since:',[x.text[:90] for x in w.log if x.tick>struck and 'shot at' in x.text][:4],'| the strangers:',w.submit('the strangers').text[:160],'| her mark:',w.submit('the guns').text[:160])
    for k in range(240):
        b=bearing_and_distance(w.position,sq.position)[0]%360; k%5==0 and w.submit(f'steer {b:.0f}'); w.run(60)
        if any(x.kind=='action.enemy_struck' for x in w.log): told=next(x.tick for x in w.log if x.kind=='action.enemy_struck'); print('   told as she shows again, at',round(nm(w.position,sq.position),2),'miles'); break
if told: w.run(300)
print('TOLD',told,'| after',None if told is None or struck is None else told-struck,'s'); [print('  ',r) for r in rows]
for x in w.log:
    if x.kind.startswith(('action','battery','fire','colours','lookout.lost','lookout.sail_lost','lookout.light')) and (x.severity.name in('URGENT','NOTABLE') or 'truck' in x.text or 'light' in x.text or 'out of sight' in x.text): print('    ',x.tick,x.kind,x.text[:150])
print('WITNESSES',{v.name:[str(getattr(v,a))[:200] for a in ('id',)]+['MARKS US' if 'the ship' in str(getattr(getattr(v,'brain',None),'pirates','')) or 'the ship' in str(getattr(getattr(getattr(v,'crew',None),'captain',None),'pirates','')) else 'no mark of us',round(nm(w.position,v.position),1)] for v in w.vessels.vessels},'| the relations',[(x.tick,x.text[:200]) for h in w.hulls.values() for x in h.log if 'false' in x.text.lower()][:6])
if saved:
    sig=lambda w:[(x.tick,x.text) for h in w.hulls.values() for x in h.log]
    for r in ('checkpoint',replay.BY_TRANSCRIPT,replay.BY_ACTS):
        x=replay.load_report(saved,ship_factory)[0] if r=='checkpoint' else replay.replay(json.load(open(saved)) if 'json' in globals() else __import__('json').load(open(saved)),ship_factory,road=r); x.run(w.clock.tick-x.clock.tick); print('SAVED as she struck, by',r,'the same',sig(x)==sig(w))
