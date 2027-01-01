import sys; M=sys.argv[1]; sys.argv=['x','none']
exec(open(__import__('os').environ['S']+'/bt/succ.py').read())
from freesail.agents import Fake,Harness,SamplingPolicy,call,reply
from freesail.agents import agent as A
def seat(w,mk,R,name):
    H1=Harness(w,mk(SamplingPolicy.in_lockstep(60,'notable','urgent'),world=w),Fake(R,when_done=reply('',call('stand_by',until='ten minutes')))); H1.model_name,H1.door=name,'runner'; H1.start(); return H1
if M=='officer':  # the officer of the watch, a stand-in, goes to the boat himself; and is put in the captain's boat
    w,h=make([(0,12),(30,20)]); w.run(900); f=w.__dict__['_own']
    mk=next((v for k,v in vars(A).items() if callable(v) and k in('officer','officer_of_watch','watch_officer','officer_of_the_deck')),None); print('maker',mk, [k for k,v in vars(A).items() if callable(v) and 'office' in k.lower()])
    from freesail.agents.harness import _stations_held
    H1=seat(w,lambda p,world:A.captain(p,world=world) if mk is None else mk(p,world=world),[reply('',call('stand_by',until='a glass'))],'the fake officer'); w.run(60); off=f.stations.holder('officer of the watch'); print('officer',getattr(off,'name',None))
    w.submit('go to the boat'); w.run(60); b=w.own; hs=h.people.find('the surgeon')
    for p in (off,f.people.find('the surgeon'),hs): p.hull=str(b.id); p.where='stern sheets'
    n=books(f),books(h); setsea(w,'very heavy'); t=w.clock.tick; w.run(11*60+5); show(f,t); print(' Harpy:'); show(h,t,('drown','lost','command')); print('   books',n,'->',books(f),books(h),'dead',dead(w)); print('   seat',H1.agent.released,getattr(H1.agent,'released_reason','')); print('   watch holder',getattr(f.stations.holder('officer of the watch'),'name',None)); print('   last told',[str(x.content)[:400] for x in H1.turns[-1:]])
    w.run(1800); q(w,'who has the deck','the captain','the surgeon','set the jib',n=300)
if M=='director':
    for o in ('aboard: the boat swamped','aboard: the boat stove','aboard: the boat gone adrift'):
        w,h=make([(0,12),(30,20)]); w.run(900); f=w.__dict__['_own']; w.submit('go to the boat'); w.run(60); setsea(w,'heavy'); t=w.clock.tick; e=w.world_order(o,'the test'); print('##',e.text[:200]); w.run(60); show(f,t); print('   ',books(f),dead(w))
    w,h=make([(0,12),(30,20)]); w.run(900); setsea(w,'very heavy'); hs=w.people.find('the surgeon').name; e=w.world_order(f'person: "{hs}" goes aboard the Harpy by the boat','the test'); print('## director, very heavy:',e.data.get('result'),e.text[:260])
if M=='rules':
    from tests.test_prizes import _struck_brig
    from freesail.world.captains import Captain
    from freesail.world.prizes import is_prize
    w,brig,_h=_struck_brig(); c=w.own.captain=Captain(w,'cruise off Ushant'); w.run(120); c.state,c._stranger='taking possession',brig.id; print('sea',B.the_sea(w)); t=w.clock.tick
    for k in range(40):
        w.run(60)
        if is_prize(brig): print('   fair: taken after',k+1,'min'); break
    show(w,t,('possession','prize','too much','lie by'),200)
