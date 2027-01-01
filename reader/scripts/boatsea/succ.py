from lib import *
from dataclasses import replace
from freesail.world import knowledge
def setsea(w,state):
    s=w.__dict__['_own'].sea; r=type(s).reading; s.reading=lambda: replace(r(s),state=state,words=f'a {state} sea')
def books(f): c=f.ship.extra['crew']; return len(c.sailors),len(getattr(c,'dead',None) or [])
def dead(w): return [(p.name,p.where,p.hull) for p in w.registry.persons() if p.dead]
m=sys.argv[1]; G2=[(0,12),(30,20),(60,30),(120,40),(240,50),(600,50)]
if m=='others':  # an officer of ours, one of a seat, and the Harpy's surgeon, in our boat, by the director's word
    from freesail.agents import Fake,Harness,SamplingPolicy,call,reply
    from freesail.agents import agent as A
    w,h=make([(0,12),(30,20)]); w.run(900); f=w.__dict__['_own']; 
    mk=getattr(A,'officer_of_the_watch',None) or getattr(A,'officer',None); print([x for x in dir(A) if 'offic' in x.lower() or 'watch' in x.lower()][:8])
    H1=None
    if mk:
        H1=Harness(w,mk(SamplingPolicy.in_lockstep(60,'notable','urgent'),world=w),Fake([reply('',call('stand_by',until='a glass'))],loop=True)); H1.model_name,H1.door='the fake officer','runner'; H1.start(); w.run(60)
        print('   officer of the watch is',getattr(f.stations.holder('officer of the watch'),'name',None))
    q(w,'go to the boat'); w.run(60); b=w.own; who=getattr(f.stations.holder('officer of the watch'),'name',None) or 'Mr Pearce'; hs=h.people.find('the surgeon').name
    for o in (f"aboard: {who} to the Amazon's launch",f"aboard: {hs} to the Amazon's launch","aboard: Mr Pascoe to the Amazon's launch"):
        e=w.world_order(o,'the test'); print('   D>',o,'->',e.data.get('result'),e.text[:260])
    print('   in her:',[p.name for p in w.registry.aboard(str(b.id))]); n=books(f),books(h); t=w.clock.tick; setsea(w,'very heavy'); w.run(11*60); show(f,t); print('   books ours, Harpy',n,'->',books(f),books(h)); print('   dead',dead(w))
    if H1: print('   the seat released',H1.agent.released,getattr(H1.agent,'released_reason','')); print('   holder now',getattr(f.stations.holder('officer of the watch'),'name',None))
    w.run(1800); q(w,'who has the deck','the captain','the people','muster',n=400)
if m=='orders': # every order that puts a boat on the water, very heavy; out at sea and in the port's own water
    for at in ((49.5,-5.5),(50.14,-5.03)):
        w,h=make([(0,12),(30,20)],at=at,off_nm=.4); w.run(900); o=w.people.find('the surgeon').name; setsea(w,'very heavy'); print('## at',at)
        for x in ('go to the boat','go to the cutter','go to the jolly boat',f'send the boat to the Harpy with {o}','send the boat to the Harpy','send the boat ashore','send the boat ashore for water','send the boat to the quay','send a letter ashore','lay out the kedge','lay out the kedge to the N','warp her to the N','tow her with the boat','veer the boat astern','go ashore','go aboard the Harpy','send Mr Pearce to the Harpy','ask the captain of the Harpy aboard','dine the captain of the Harpy','transfer ten hands to the Harpy','send ten hands to the Harpy','send 5 tons of water to the Harpy','sound ahead with the boat','fish','send for the pilot','signal for a pilot'):
            b=w.dealings.boat.away; e=w.submit(x); a=w.dealings.boat.away; print(f'   > {x} -> [{e.kind}] {e.text[:170]}', '*** BOAT AWAY' if a and not b else ''); 
            if a: w.run(1); 
            if w.own is not w.__dict__['_own']: w.submit('come aboard'); w.run(400)
if m=='fair': # fair weather: an errand, a recalled one, a prize, a visit, saved with the boat away, by the three roads
    from freesail.core import replay as R; from freesail.api.session import ship_factory; from pathlib import Path
    w,_=make([(0,10),(600,10)],consort=None); d=lambda v,a,b:f"{int(abs(v))} {abs(v)%1*60:.2f} {a if v>=0 else b}"; p=destination(w.position,90,.45*1852)
    r=w.world_order(f'ship: a brig-sloop "Harpy" of Britain at {d(p.lat_deg,"N","S")} {d(p.lon_deg,"E","W")}, patrolling off the Lizard within 30 miles, intent: keep the station off the Lizard within 30 miles','the test'); print(r.text[:90]); w.run(120); o=w.people.find('the surgeon').name
    q(w,f'send the boat to the Harpy with {o}'); w.run(300); f=Path(os.environ['S'])/'bt/fair.json'; R.save_to_file(w,f)
    def on(g,t): a=g.dealings.boat.away; g.run(4000); pp=g.people.find(o); print('  ',t,'away when saved',a,'| after',g.dealings.boat.away,g.dealings.boat.lost,'|',o,pp.hull,pp.where,'| books',books(g.__dict__['_own']),g.log.digest()[:12])
    on(w,'played on'); show(w,300,('boat','launch'))
    for how in ('checkpoint','replay','until'):
        if how=='replay': R.checkpoint_path(f).unlink()
        g,rep=R.load_report(f,ship_factory,**({'until_tick':500} if how=='until' else {})); print('##',how,rep.how,' / '.join(rep.words)[:200]); on(g,how) if how!='until' else None
if m=='deathsave': # lost, then saved, opened by the three roads
    from freesail.core import replay as R; from freesail.api.session import ship_factory; from pathlib import Path
    w,_=make(G2,consort=None); w.run(900)
    while sea(w)[0]!='heavy': w.run(60)
    w.run(1200); print(w.submit('go to the boat').text[:80])
    while not w.__dict__['_own'].dealings.boat.lost and w.clock.tick<90000: w.run(300)
    print('lost at',[e.tick for e in w.__dict__['_own'].log if e.kind=='boat.lost'],books(w.__dict__['_own'])); f=Path(os.environ['S'])/'bt/ds.json'; R.save_to_file(w,f); w.run(1800); print('  on',w.people.captain.name,books(w.own),w.log.digest()[:12])
    for how in ('checkpoint','replay','until'):
        if how=='replay': R.checkpoint_path(f).unlink()
        g,rep=R.load_report(f,ship_factory,**({'until_tick':1000} if how=='until' else {})); print('##',how,rep.how,' / '.join(rep.words)[:200]); 
        if how!='until': g.run(1800); print('  on',g.people.captain.name,books(g.own),g.log.digest()[:12],knowledge.players_person(g).name)
if m=='small':
    w,h=make([(0,0),(600,0)],consort=None); w.run(600); q(w,'the boats','tow her with the cutter to the N','tow her with the first cutter to the N'); w.run(60); q(w,'where is the boat','the boat alongside'); w.run(600); q(w,'tow her with the barge','tow her with the long-boat','tow her with the boat to the N'); w.run(300); q(w,'steer 90','keep her full','the boat alongside'); w.run(600); q(w,'hoist out the barge','hoist out the launch','send the cutter ashore','the sea'); q(w,'go to the jolly boat','the sea','come alongside'); w.run(600); q(w,'the boat')
