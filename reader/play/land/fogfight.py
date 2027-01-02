"""At anchor in Carrick Road in fog of a cable, a French cutter at anchor a cable off. We engage her, veer cable till the fog hides her, and she strikes unseen. What is our deck told, and when; the fog lifting or our heaving in shows her. fogfight.py K [save]"""
import sys,json; exec(open(sys.argv[1]+'/scene.py').read().replace('seed=7','seed=3')); from freesail.world.geo import destination
at=parse_position('50 09.1 N 5 02.2 W'); e=destination(at,0.0,0.75*185.2); P=lambda p: dict(lat_deg=round(p.lat_deg,6),lon_deg=round(p.lon_deg,6))
w=game(P(at),heading=270,ships=[dict(id='renard',description='brig-sloop',name='Renard',nation='france',position=P(e),lies='at anchor',goal='patrolling off Falmouth within 5 miles',free_intent='lie at an anchor and wait',colours='shown')],wind=(270,10),vis='a cable',orders=['let go the best bower'],cap=4); v=w.vessels.get('renard'); u=w.clock.tick
def st(): return f'{w.clock.ship_time:%H:%M} {nm(w.position,v.position)*10:.2f} cables, we have her {has(w,v)}, struck {v.struck}'
w.run(300); print(st()); [say(w,o) for o in ('the strangers','beat to quarters','cast loose the guns')]; w.run(420)
for o in ('engage her on both sides','fire as they bear','veer to ninety fathoms'): say(w,o)
struck=told=saved=None
for k in range(150):
    w.run(60); T=[x for x in w.log if x.kind=='action.enemy_struck']
    if k%10==0: print('  ',st(),'| last of the guns:',[x.text[:110] for x in w.log if 'shot at' in x.text][-1:])
    if v.struck and not struck:
        struck=w.clock.tick; print('SHE STRIKES in truth',struck,st()); 
        if 'save' in sys.argv: saved='/tmp/claude-0/s/844017601523/scratchpad/w5/ff-'+os.path.basename(os.getcwd())+'.json'; replay.save_and_say(w,saved)
    if struck and w.clock.tick-struck>900: break
T=[x for x in w.log if x.kind=='action.enemy_struck']; print('TOLD',[(x.tick,x.text) for x in T],'| shot at her after she struck:',[(x.tick,x.text[:100]) for x in w.log if struck and x.tick>struck+60 and 'shot at' in x.text][:6])
for o in ('the strangers','the guns','hail the brig','send the boat to the brig with Mr Pearce','take possession of the brig','cease firing','heave in to thirty fathoms','heave short'): say(w,o)
for k in range(40):
    w.run(60)
    if len([x for x in w.log if x.kind=='action.enemy_struck']): break
print('THEN',st(),[(x.tick,x.text[:130]) for x in w.log if x.kind=='action.enemy_struck' or 'ail ho' in x.text][-3:]); w.run(120); [say(w,o) for o in ('the strangers','take possession of the brig')]
if saved:
    sig=lambda w:[(x.tick,x.text) for h in w.hulls.values() for x in h.log if x.tick<=struck+900]; 
    for r in ('checkpoint',replay.BY_TRANSCRIPT,replay.BY_ACTS):
        x=replay.load_report(saved,ship_factory)[0] if r=='checkpoint' else replay.replay(json.load(open(saved)),ship_factory,road=r); x.run(900); print('SAVED as she struck unseen, by',r,'the same a quarter of an hour on',sig(x)==sig(w))
