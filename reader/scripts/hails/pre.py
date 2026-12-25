# hails before the director is seated: the player's, a far captain's (a model), a visiting captain's ship; then seated, a hail after; saved, every road
from lib import *
from freesail.api.session import ship_factory
from freesail.core import replay as R
def logs(w):
    d={'own':[(e.tick,e.kind,e.text) for e in w.log],'director':[(e.kind,e.text) for e in D.log_of(w).entries]}
    for k,h in w.hulls.items(): d[h.ship.name]=[(e.tick,e.kind,e.text) for e in h.log]
    return d
def play(case):
    w=hove_to_world(); D.set_brief(w,"quiet-passage",source="the test")
    for x in (CREWED,'ship "Nancy": order heave to for a watch'): assert w.world_order(x).data.get('result')=='done'
    w.run(125)
    if case in('visiting','boat home'):
        A=K.station_world(w,"Nancy")[1]; q=[]; man=A.people.captain
        def act(last,_t):
            if 'go' not in q: q.append('go'); return reply("",call("submit_order",text="send the boat to the Amazon with the captain"))
            if len(q)==1 and str(man.hull)==str(w.own.id) and case=='boat home': q.append('home'); return reply("",call("submit_order",text="come aboard"))
            return Reply()
        h=Harness(A,captain(SamplingPolicy.in_lockstep(60,"notable","urgent"),world=A),Fake([act],loop=True),save=lambda a,b:None); h.model_name,h.door="the fake","runner"; h.start()
        for _ in range(200):
            w.run(10)
            if (case=='visiting' and str(man.hull)==str(w.own.id)) or (case=='boat home' and 'home' in q and man.where=='boat'): break
        print('   his place',man.hull,man.where)
    e=w.submit(HAIL); print('   ',e.text[:120]); w.run(3); w.submit("ask the cook what is for dinner"); w.run(3)
    dh=director(w,"a watch"); at=w.clock.tick; w.submit("hail the brig: what news?"); w.run(3); print('   director then',[(x.get('reason'),(x.get('word') or '')[-230:-120]) for x in woke(dh,at)],'log',[x[1][:80] for x in logs(w)['director'] if x[0]=='director.asked'])
    w.run(200); p=Path(tempfile.mktemp(suffix='.json')); R.save_to_file(w,p); d=json.loads(p.read_text()); a=logs(w)
    for road in('checkpoint',R.BY_TRANSCRIPT,R.BY_ACTS):
        try: x=R.load_report(p,ship_factory)[0] if road=='checkpoint' else R.replay(d,ship_factory,road=road); b=logs(x)
        except Exception as ex: print('  ',road,'EXC',repr(ex)[:200]); continue
        bad=[k for k in a if a[k]!=b.get(k)]; print('  ',case,road,'same' if not bad else 'DIFFERS '+str(bad))
        for k in bad:
            i=next((i for i,(m,n) in enumerate(zip(a[k],b.get(k,[]))) if m!=n),min(len(a[k]),len(b.get(k,[])))); print('       ',k,str(a[k][i:i+1])[:200],'|',str(b.get(k,[])[i:i+1])[:200])
for c in('player','visiting','boat home'): print('==',c); play(c)
