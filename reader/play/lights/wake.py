"""Our officer, a stand-in, stands by until a signal is seen, read or answered: woken by what, and when. wake.py K"""
import sys; K_=sys.argv[1]; exec(open(K_+'/scene.py').read())
from freesail.agents import Harness, SamplingPolicy, reply; from freesail.agents.fake import Fake; from freesail.agents import agent as AG
def go(until,act,ships,start='1805-06-12T23:00'):
    w=world(ships,start=start); w.run(120); st=AG.officer(SamplingPolicy.in_lockstep(600,'notable','urgent'),10**6,world=w); f=Fake([reply('')],loop=True); h=Harness(w,st,f); h.start(); w.run(5)
    print('\n==',start[11:],until,'|',act); print('  ',h.stand_by(until)); t=w.clock.tick
    if act: say(w,act)
    for k in range(40):
        w.run(30)
        if not h.agent.standing_by: break
    print('   standing by still' if h.agent.standing_by else f'   WOKEN at +{w.clock.tick-t}','| our log',[(x[0]-t,x[1],x[2][:70]) for x in lines(w.log,t,('signal','lookout.light','lookout.sighting'))][:12])
far=[consort(1.8)]
for u in ('a signal seen','a signal read','a signal answered'): go(u,'make the signal to tack',far)
go('a signal seen','',far)
go('a signal seen','hoist the stern lantern',[consort(1.8,True)])
go('a signal seen','make the signal to tack',[consort(3.6)])
for u in ('a signal seen','a signal answered'): go(u,'make the signal to tack',far,'1805-06-12T11:00')
# a stranger's answer: a French ship answering a French light in our sight is a light and no more
print('\n#### the consort signals to us'); w=world([consort(1.8)]); w.run(120); st=AG.officer(SamplingPolicy.in_lockstep(600,'notable','urgent'),10**6,world=w); h=Harness(w,st,Fake([reply('')],loop=True)); h.start(); w.run(5); print(h.stand_by('a signal seen')); v=w.vessels.find('Medusa'); t=w.clock.tick
with w.as_hull(v.crew): print('Medusa >',w.submit('make the signal to tack').text[:200])
for k in range(40):
    w.run(30)
    if not h.agent.standing_by: break
print('standing by still' if h.agent.standing_by else f'WOKEN at +{w.clock.tick-t}',lines(w.log,t)[:4]); w.run(60); say(w,'answer the signal'); t=w.clock.tick; w.run(400); print('ours',lines(w.log,t)); print('hers',lines(crewlog(v),t))
