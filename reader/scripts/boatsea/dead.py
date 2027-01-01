from lib import *
from freesail.crew import health as H
from freesail.world import knowledge
def after(w,t):
    show(w,t,None,260); q(w,'the captain','who has the deck','where am I','set the jib','go below','come on deck','the officer of the watch','go to the boat',n=260)
    f=w.__dict__['_own']; c=f.people.captain; print('   people.captain:',c.name,c.role,'dead',c.dead,'| station captain:',getattr(f.stations.holder('captain'),'name',None),'| command_passed_to',getattr(f.people,'command_passed_to',None),'| players person',getattr(knowledge.players_person(w),'name',None))
m=sys.argv[1]
def killed(w):
    c=w.people.captain; cr=w.ship.extra['crew']; s=cr.by_id[c.sailor_id]; s.hurt='killed'; s.hurt_how='a splinter'; H.health_of(w.ship); H_=[x for x in vars(H).values() if isinstance(x,type) and hasattr(x,'_station_killed')][0]; k=w.health if hasattr(w,'health') else None
    (k or H_(w))._station_killed(c,s)
def sunk(w):
    q(w,'go to the boat'); w.run(60)
    from dataclasses import replace
    s=w.__dict__['_own'].sea; r=type(s).reading; s.reading=lambda: replace(r(s),state='very heavy',words='a very heavy sea'); w.run(12*60)
if m in('killed','sunk'):
    w,h=make([(0,12),(30,20)]); w.run(900); t=w.clock.tick; (killed if m=='killed' else sunk)(w); w.run(120); after(w,t)
if m in('model','modelkilled'):
    from freesail.agents import Fake,Harness,SamplingPolicy,call,reply
    from freesail.agents.agent import captain
    w,h=make([(0,12),(30,20)]); w.run(900); H1=Harness(w,captain(SamplingPolicy.in_lockstep(60,'notable','urgent'),world=w),Fake([reply('',call('stand_by',until='a glass'))],loop=True)); H1.model_name,H1.door='the fake captain','runner'; H1.start(); w.run(60); t=w.clock.tick
    if m=='model':
        e=w.submit('go to the boat',actor='captain'); print(e.text[:200]); 
        from dataclasses import replace
        w.run(60); s=w.__dict__['_own'].sea; r=type(s).reading; s.reading=lambda: replace(r(s),state='very heavy',words='a very heavy sea'); w.run(12*60)
    else: killed(w)
    w.run(600); print('released',H1.agent.released,getattr(H1.agent,'released_reason',''),'turns',len(H1.turns)); f=w.__dict__['_own']; print([str(x.content)[:300] for x in H1.turns[-3:]]); txt=' '.join(str(x.content) for x in H1.turns[1:]); print('told dead:', 'person is dead' in txt, 'told sea:', 'more sea than she can live in' in txt,'lost with her' in txt); after(w,t)
if m=='visitor':
    # the surgeon and Mr Pearce in the boat with the captain? a crew of the muster
    w,h=make([(0,12),(30,20)]); w.run(900); n=len([x for x in w.ship.extra['crew'].sailors]); t=w.clock.tick; sunk(w); print('hands on the muster',n,'->',len([x for x in w.ship.extra['crew'].sailors]),'hurt',[ (x.name,x.hurt) for x in w.ship.extra['crew'].sailors if x.hurt][:6]); q(w,'the state of the crew','the crew','the sick list','how many hands')
