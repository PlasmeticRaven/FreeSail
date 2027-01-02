"""A prize of ours lies under the west side of Pendennis; we lie at anchor in Carrick Road, the head between. Where is she said to be, minute by minute, and do the other orders agree. prize-in.py K HOUR [save]"""
import sys,json; exec(open(sys.argv[1]+'/scene.py').read()); H=sys.argv[2]; PLACE='50 09.1 N 5 02.2 W'
w=game(PLACE,start=f'1805-06-12T{H}',ships=[dict(id='renard',description='merchant brig',name='Renard',nation='france',position='50 08.35 N 5 04.0 W',course_deg=10,speed_kn=0,lies='at anchor',goal='patrolling off Falmouth within 5 miles')],orders=['let go the best bower'],wind=(225,10)); w.run(60); v=w.vessels.get('renard')
e=w.world_order('ship "Renard": a prize of the Amazon',source=knowledge.OWNER_SOURCE); print(e.data.get('result'),e.text[:150]); last=None; saved=False; sig=lambda w:[(x.tick,x.text) for h in w.hulls.values() for x in h.log]
for k in range(30):
    w.run(120); t=w.submit('the prize').text; a=t.split('prisoners,')[-1][:90]; h=has(w,v); key=('land' in a or 'out of sight' in a,h)
    if k%8==0: print('   ..',f'{w.clock.ship_time:%H:%M}',v.position,f'{v.speed_kn if hasattr(v,"speed_kn") else 0}',a)
    if key!=last:
        print(f'  {w.clock.ship_time:%H:%M}',w.daylight,f'truth {nm(w.position,v.position):.1f} miles {bearing_and_distance(w.position,v.position)[0]:.0f}, we have her {h}; done {v.done} ->',a)
        if h=='shut in' or 'sight' in a:
            for o in ('the prizes','hail the Renard','send the boat to the Renard with Mr Pearce','the strangers','the bearing of the Renard'): say(w,o)
            if 'save' in sys.argv and not saved:
                saved=True; f='/tmp/claude-0/s/844017601523/scratchpad/w5/pi-'+H[:2]+'.json'; replay.save_and_say(w,f); y=replay.trial_copy(w,raising=True); y.run(600); y.submit('the prize')
                for r in ('checkpoint',replay.BY_TRANSCRIPT,replay.BY_ACTS):
                    x=replay.load_report(f,ship_factory)[0] if r=='checkpoint' else replay.replay(json.load(open(f)),ship_factory,road=r); x.run(600); x.submit('the prize'); print('   SAVED, by',r,'the same',sig(x)==sig(y))
    last=key
    if v.done: break
print('ended well')
