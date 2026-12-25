from lib import *
mode=sys.argv[1]; p=Path(os.environ['S'])/'eg'/(sys.argv[2]+'.json')
def logs(w): return {h.ship.name:[(e.tick,e.kind,e.text) for e in h.log] for h in w.hulls.values()}
def play():
    w=sea(); v=min((v for v in w.vessels.vessels if v.brain and v.brain.intent and any(d.id==v.id for d in w.business.drawn)),key=lambda v:(v.position.lon_deg)); _,crew=K.station_world(w,v.name); k=[0]
    # sailed there by orders of the station itself: a captain that steers west each time asked; begun near the edge by the director's hand? the scene moves her by hand before anything is journaled, so use the plan's own water
    st_=[0]
    def act(l,t):
        st_[0]+=1
        return reply("",call("submit_order",text="steer west"),call("stand_by",until="eight bells")) if st_[0]==1 else reply("",call("stand_by",until="eight bells"))
    h=seat(crew,captain,[act]); return w,v,crew,h
w,v,crew,h=play(); west=w.business.bounds[2]; print(v.name,pos(v),'edge',west,h.agent.state)
if mode=='go':
    n=0
    while w.clock.tick<5*3600 and (v.position.lon_deg>west-0.05) and not v.done: w.run(600)
    print('at',w.clock.ship_time,st(w,v)); w.run(1800); R.save_to_file(w,p); print(st(w,v)); a=logs(w); d=json.loads(p.read_text())
    for road in('checkpoint',R.BY_TRANSCRIPT,R.BY_ACTS):
        x=R.load_report(p,ship_factory)[0] if road=='checkpoint' else R.replay(d,ship_factory,road=road); b=logs(x); y=x.vessels.get(v.id); print(road,'same' if a==b else 'DIFFERS '+str([k for k in a if a[k]!=b.get(k)]),y is not None and (pos(y),y.done))
if mode=='read':
    x,rep=R.load_report(p,ship_factory,replay_anyway=True); print(rep.how,rep.road,rep.words)
    Path(str(p).replace('.json','.checkpoint')).unlink(missing_ok=True); x,rep=R.load_report(p,ship_factory,replay_anyway=True); print(rep.how,rep.road,rep.words)
