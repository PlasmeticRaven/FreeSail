"""Asleep: which questions are answered with a figure; paused: an officer's and a captain's question."""
import sys; sys.argv=["x","asleep"]
import p37b as P
from freesail.agents import tools as T
M=P.make("model"); A=[]
for t in P.ASK:
    a=P.ask(M,t).get("a","");
    if "to be had" not in a: A.append(a[:70].replace("\n"," "))
print(len(A),"answered asleep"); print(sorted(set(A)))
P.place="deck"; w,s,do,p=P.make("model")
print(w.submit("pause the officer of the watch").text[:120],"| paused:",s.agent.paused)
import freesail.agents.agent as AA; s.agent.state=AA.PAUSED
print("officer paused:",do("where am i")[:150])
from freesail.agents.agent import captain, SamplingPolicy
from freesail.agents import Harness, Fake
from freesail.agents.fake import Reply
h=Harness(w,captain(SamplingPolicy.in_lockstep(60,"notable"),world=w),Fake([Reply()],loop=True)); h.start(); w.run(2)
import freesail.agents.agent as AA
h.agent.state=AA.PAUSED; h.agent.deck=False
print("captain paused, deck",h.agent.has_deck,"->",str(T.call(w,"captain","submit_order",{"text":"where am i"}))[:160],"| deck after",h.agent.has_deck)
