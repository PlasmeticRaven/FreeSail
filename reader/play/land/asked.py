"""Ships out of sight asked after. asked.py K prize|name|boat|sailed [save]"""
import sys,json; exec(open(sys.argv[1]+'/scene.py').read()); CASE=sys.argv[2]; U='/tmp/claude-0/s/844017601523/scratchpad/w5/as-'+CASE+'-'+os.path.basename(os.getcwd())
sig=lambda w:[(x.tick,x.text) for h in w.hulls.values() for x in h.log]
def saves(w,mins=10):
    f=U+'.json'; replay.save_and_say(w,f); y=replay.trial_copy(w,raising=True); y.run(mins*60)
    for r in ('checkpoint',replay.BY_TRANSCRIPT,replay.BY_ACTS):
        x=replay.load_report(f,ship_factory)[0] if r=='checkpoint' else replay.replay(json.load(open(f)),ship_factory,road=r); a=sig(x)==sig(w); x.run(mins*60); print('   SAVED, by',r,'the same',a,'ten minutes on',sig(x)==sig(y))
def W(o): e=w.world_order(o,source=knowledge.OWNER_SOURCE); print('  world:',o,'->',e.data.get('result'),e.text[:150])
def truth(v): return f'(in truth {nm(w.position,v.position):.1f} miles {bearing_and_distance(w.position,v.position)[0]%360:.0f}, we have her {has(w,v)})'
if CASE=='prize':
    w=game('50 09.1 N 5 02.2 W',ships=[dict(id='renard',description='merchant brig',name='Renard',nation='france',position='50 08.9 N 5 02.0 W',course_deg=200,speed_kn=2,goal='bound for 50 02.5 N 5 03.5 W',via=['50 08.1 N 5 02.9 W','50 07.6 N 5 04.8 W'])],orders=['let go the best bower'],wind=(0,10)); w.run(60); v=w.vessels.get('renard')
    W('ship "Renard": a prize of the Amazon'); w.run(60); say(w,'the prize'); W('ship "Renard": bound for 50 02.5 N 5 03.5 W'); last=None
    for k in range(24):
        w.run(600); t=[x.strip() for x in w.submit('the prize').text.split(',')]; a=w.submit('the prize').text[-60:]
        if a!=last: print(f'  {w.clock.ship_time:%H:%M}',truth(v),'->',a,'| daylight',w.daylight)
        if a!=last and 'land' in a and 'save' in sys.argv: saves(w)
        last=a
        if v.done or nm(w.position,v.position)>25: break
    for o in ('the prizes','hail the Renard','send the boat to the Renard with Mr Pearce','the bearing of the Renard'): say(w,o)
if CASE=='name':
    w=game('50 09.1 N 5 02.2 W',ships=[dict(id='act',description='a frigate',name='Active',nation='britain',position='50 08.35 N 5 04.0 W',lies='at anchor',goal='patrolling off Falmouth within 5 miles',free_intent='wait'),dict(id='other',description='merchant brig',name='Active',nation='britain',position='50 08.95 N 5 02.1 W',lies='at anchor',goal='patrolling off Falmouth within 5 miles',free_intent='wait')],orders=['let go the best bower'],wind=(0,10),cap=4); w.run(120)
    v,o_=w.vessels.get('act'),w.vessels.get('other'); W('squadron: "the road" of Britain under the ship with the Active, keep the road'); w.run(60); print('the frigate',truth(v),'the brig',truth(o_)); say(w,'the squadron'); say(w,'hail the brig: what ship is that?'); w.run(60)
    for o in ('hail the Active','hail the Active: come within hail','send the boat to the Active with Mr Pearce','keep station two cables astern of the Active','the bearing of the Active','give chase to the Active','make out the Active','signal the Active to close','make the signal to the Active to close','take possession of the Active','hail the brig','the strangers','the squadron'): say(w,o)
    'save' in sys.argv and saves(w)
if CASE=='boat':
    w=game('50 09.1 N 5 02.2 W',ships=[dict(id='nancy',description='merchant brig',name='Nancy',nation='britain',position='50 08.75 N 5 02.25 W',course_deg=200,speed_kn=3,goal='bound for 50 02.5 N 5 03.5 W',via=['50 08.1 N 5 02.9 W','50 07.6 N 5 04.8 W'],colours='shown')],orders=['let go the best bower'],wind=(0,10),cap=4); v=w.vessels.get('nancy'); ship=w.players; print(truth(v))
    for k in range(60 if 'shut' in str(has(w,v)) or '(no' not in str(has(w,v)) else 20):
        w.run(60)
        if has(w,v)=='shut in' and k>1: w.run(240); break
    print(f'{w.clock.ship_time:%H:%M}',truth(v),'the ship has her',has(w,v,ship)); [say(w,o) for o in ('the strangers','send the boat to the brig with Mr Pearce','hail the brig','give chase to the brig','go to the launch')]; [print('   ',x[1:]) for x in [(e.tick,e.text[:140]) for h in (w,ship) for e in h.log if 'shut in' in e.text]][-3:]
    for o in ('the strangers','give way','pull for the Nancy','pull for the brig','come alongside the brig'): say(w,o)
    'save' in sys.argv and saves(w)
    for k in range(50):
        w.run(60); m=(w.ship.extra.get('oars') or None)
        if k%8==0: print('  ',f'{w.clock.ship_time:%H:%M}',truth(v),f'boat heads {math.degrees(w.ship.dyn.heading):.0f}',format_position(w.position),str(getattr(m,'pulling_for',''))[:110])
    [print('   ',e.tick,e.kind,e.text[:200]) for e in w.log if e.tick>900 and e.kind.startswith(('boat','lookout'))][-12:]
if CASE=='sailed':
    pass
print('ended well')
