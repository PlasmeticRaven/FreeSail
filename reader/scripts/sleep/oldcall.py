# on the trunk: a sleeper called by a landfall the sea made, who sleeps on; an order; save. on the stage: opened every road
import os,sys; mode=sys.argv[1]; ship='topsail-schooner'; sys.argv[1:]=['x',ship]; exec(open(os.environ['S']+'/r/lib.py').read())
import json; from pathlib import Path; from tests.test_people import _behind
URG=('ship: a cutter "Lark" of Britain at 49 50.5 N 5 12 W, bound for Falmouth','aboard: fire in the galley','aboard: a leak in the hold','aboard: the fore topmast sprung')
D=Path(os.environ['S'])/'s'/'sv2'
def hands(w): return (w.people.captain.where, w.people.captain.needs.asleep if w.people.captain.needs else None, round(float(getattr(w.ship,'heading_deg',0) or 0)), {k:str(getattr(v,'state',''))[-10:] for k,v in w.ship.sails.items() if 'jib' in k})
if mode=='write':
    ship='frigate-36'
    for frm in('deck','cabin'):
        g=at_sea(ship,14,pos={"lat_deg":49.86,"lon_deg":-5.20},wind=14.0); g.d.submit('steer north')
        from freesail.agents import Fake,Harness,SamplingPolicy,call,reply; from freesail.agents.agent import officer
        c=g.w.people.captain; made=[]
        def act(last,_t,g=g,c=c,made=made):
            if c.needs and c.needs.asleep and not made: made.append(1); return reply("",call("submit_order",text="call the captain: the land is close"),call("submit_order",text="tell the captain the land is close"))
            return reply("",call("stand_by",until="2 minutes"))
        h=Harness(g.w,officer(SamplingPolicy.in_lockstep(120,'notable','urgent'),world=g.w),Fake([act],loop=True),save=lambda a,b:None); h.model_name,h.door='the fake','runner'; h.start(); g.d.submit('you have the deck')
        g.run(75*60,show='xx')
        if frm=='cabin': g.d.submit('go below')
        print(frm,g.t(),one(g.d.submit('sleep').text,60)); k=0
        n=len(g.w.log); g.w.run(300)
        print('   called at',g.t(),[(e.severity.value,e.kind,one(e.text,90)) for e in list(g.w.log)[n:] if e.kind in('report.called','agent.told')][:8],hands(g.w)); g.w.run(120); p=D/f'{frm}-a.json'; replay.save_to_file(g.w,p); g.T('set the jib','wear ship'); g.w.run(300); print('   ',hands(g.w)); p=D/f'{frm}-b.json'; replay.save_to_file(g.w,p); (D/f'{frm}-b.log').write_text('\n'.join(f'{e.tick} {e.kind} {e.text}' for e in g.w.log)); (D/f'{frm}-a.log').write_text(''); print('   state',hands(g.w))
else:
    for frm in('deck','cabin'):
        for s in('a','b'):
            p=D/f'{frm}-{s}.json'; d=json.loads(p.read_text())
            for road in('checkpoint',replay.BY_TRANSCRIPT,replay.BY_ACTS):
                x=replay.load_report(p,ship_factory)[0] if road=='checkpoint' else replay.replay(d,ship_factory,road=road)
                got='\n'.join(f'{e.tick} {e.kind} {e.text}' for e in x.log); want=(D/f'{frm}-b.log').read_text(); 
                a=got.split('\n'); b=want.split('\n')[:len(a)]; i=next((i for i,(m,n) in enumerate(zip(a,b)) if m!=n),None)
                print(frm,s,road,hands(x),'log as played' if i is None else ('DIFFERS',a[i][:110],'| played',b[i][:110])); 
