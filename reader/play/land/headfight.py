"""A French brig-sloop lies at anchor; we engage her under easy sail and pass behind a head within gunshot, and come out. Are rounds fired through the land, is the mark kept, what is the deck told. Spots found by the chart. headfight.py K [save]"""
import sys,json; exec(open(sys.argv[1]+'/scene.py').read()); from freesail.world.geo import destination; from freesail.world.chart import load_chart
c=load_chart('atlantic-east'); P=lambda p: dict(lat_deg=round(p.lat_deg,6),lon_deg=round(p.lon_deg,6))
# off Pendennis, by the game's own rule: whole for five cables' run, behind the head for four, open again after
a,b,g=Position(50.1455,-5.039),Position(50.13965,-5.039),270
end=destination(b,g,30000.0)
w=game(P(b),heading=g,speed=3,ships=[dict(id='renard',description='brig-sloop',name='Renard',nation='france',position=P(a),lies='at anchor',goal='patrolling off Falmouth within 5 miles',free_intent='lie at an anchor and wait',colours='shown')],wind=(0,9),orders=['set the topsails',f'steer {g}'],cap=4,vis='the horizon'); v=w.vessels.get('renard')
[say(w,o) for o in ('beat to quarters','cast loose the guns')]
w.run(60)
say(w,'engage her on both sides'); was=None; saved=None; turned=None; shots=[]
for k in range(90):
    n0=len(w.log); w.run(30); h=has(w,v); d=nm(w.position,v.position); new=[x.text[:100] for x in list(w.log)[n0:] if 'shot at' in x.text or 'shut in' in x.text or 'opens' in x.text or 'struck her col' in x.text or 'mark' in x.text.lower()]
    true=''
    if (h,true)!=was or new: print('  ',f'{w.clock.ship_time:%H:%M:%S}',round(d,2),h,true,new); 
    if not turned and k>=(18 if 'early' in sys.argv else 34):
        if 'save' in sys.argv: saved='/tmp/claude-0/s/844017601523/scratchpad/w5/hf-'+os.path.basename(os.getcwd())+'.json'; replay.save_and_say(w,saved)
        b_=bearing_and_distance(w.position,v.position)[0]; turned=round((b_-90)%360); w_mark=w.clock.tick; say(w,f'steer {turned}'); say(w,'the strangers')
    was=(h,true)
    if v.done or d>6: break
[say(w,o) for o in ('the strangers','the guns')]
if saved:
    sig=lambda w:[(x.tick,x.text) for h in w.hulls.values() for x in h.log if x.tick<w_end]; w_end=w.clock.tick
    for r in ('checkpoint',replay.BY_TRANSCRIPT,replay.BY_ACTS):
        x=replay.load_report(saved,ship_factory)[0] if r=='checkpoint' else replay.replay(json.load(open(saved)),ship_factory,road=r); x.submit(f'steer {turned}'); x.submit('the strangers'); x.run(w_end-x.clock.tick); print('SAVED as she was shut in, by',r,'the same but for the last questions',len([1 for p,q in zip(sig(x),sig(w)) if p!=q])==0)
