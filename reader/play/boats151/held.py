"""The Juno's captain's station held by the repository's own stand-in: whose word takes hands. held.py K"""
import sys; K_=sys.argv[1]; exec(open(K_+'/scene.py').read())
from freesail.agents import Harness, SamplingPolicy, reply; from freesail.agents.fake import Fake; from freesail.agents import agent as AG
w,j=scene(); pol=SamplingPolicy.in_lockstep(600,'notable','urgent'); st=AG.captain(pol,10**6,world=j); h=Harness(j,st,Fake([reply('')],loop=True)); h.start(); w.run(5); t=w.clock.tick
for o in ('send the boat to the Juno for ten hands','send the boat to the Juno for her people','send the boat to the Juno for her hands','send the boat to the Juno with ten hands'): say(w,o)
home(w); count(w,j,'held'); say(w,'send the boat to the Juno for our hands'); home(w); count(w,j,'ours home'); say(w,'send the boat to the Amazon with ten hands',j)
for k in range(60): w.run(30)
count(w,j,'by his word'); told(w.players,t,('company','boat')); told(j,t,('company','boat'))
