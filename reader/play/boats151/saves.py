"""A save in the middle by three roads. saves.py K DIR"""
import sys,pathlib,json; K_=sys.argv[1]; exec(open(K_+'/scene.py').read()); O=pathlib.Path(sys.argv[2]); O.mkdir(exist_ok=True,parents=True)
L=lambda w:[[(e.tick,e.kind,e.text) for e in h.log] for h in (w.players,w.hulls['juno'])]
def st(w): j=w.hulls['juno']; o=w.players; return hands(o),hands(j),marks(o),marks(j),len(o.dealings.boat.hands),len(o.dealings.boat.loads),o.dealings.boat.take,sorted(p.name for p in o.people.all if p.aboard and str(p.hull)==str(j.id))
def case(name,orders):
    w,j=scene()
    for o,k in orders: say(w,o) if o else None; w.run(k)
    f=O/(name+'.json'); replay.save_and_say(w,f); a=st(w); w.run(4000); end=L(w),st(w); print('==',name,'at the save',a[:7],'at the end',end[1][:7])
    for road in ('checkpoint','transcript','acts'):
        if road=='checkpoint': c,r=replay.load_report(f,ship_factory); how=r.how
        else: c=replay.replay(json.loads(f.read_text()),ship_factory,road=dict(transcript=replay.BY_TRANSCRIPT,acts=replay.BY_ACTS)[road]); how=road
        s=st(c)==a; c.run(4000); print('  ',how,'same at the save',s,'| same end',st(c)==end[1],'| both logs the same',L(c)==end[0],flush=True)
case('lent-first-load-away',[('send the boat to the Juno with fifteen hands',300)])
case('lent-between-loads',[('send the boat to the Juno with fifteen hands',900)])
case('taken-in-the-boat',[('send the boat to the Juno for twenty hands',700)])
case('taken-second-trip',[('send the boat to the Juno for twenty hands',1500)])
case('going-home',[('send the boat to the Juno for twenty hands',2600),('send the boat to the Juno with her hands',300)])
case('people',[('send the boat to the Juno for her people',700)])
