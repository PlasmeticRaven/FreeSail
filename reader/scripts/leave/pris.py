# ON THE OLDER TREE: the player a prisoner aboard the Medusa, a model her officer; the player tells the officer to do things. The Medusa is put on the sea by a test's hand, so only the checkpoint's road speaks
import sys,os; sys.path.insert(0,os.getcwd())
from freesail.agents import Fake,Harness,SamplingPolicy,call,reply
from freesail.agents.agent import officer
from freesail.core import replay
from tests.test_captive import _struck_to_a_crewed_frigate
w,x=_struck_to_a_crewed_frigate(); h=Harness(x,officer(SamplingPolicy.in_lockstep(600,'notable','urgent'),world=x),Fake([],when_done=reply("",call("stand_by",until="eight bells"))),save=lambda a,b:None); h.model_name,h.door='the fake','runner'; h.start(); w.run(60)
for t in('you may heave to','tell the officer of the watch to set the royals','tell the officer of the watch: you may tack ship'):
    e=w.submit(t); print(t,'=>',e.kind,' '.join(e.text.split())[:200],e.actor)
w.run(60); print('leave',[str(g) for g in h.agent.grants],list(h.agent.told))
if hasattr(h.agent,'leaves_said'): print('by this build',h.agent.leaves_said())
if len(sys.argv)>1: replay.save_to_file(w,sys.argv[1])
