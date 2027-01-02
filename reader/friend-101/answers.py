"""Asked which she is, the officer answers as he was bidden, through the whole of his door."""
import os,sys
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
from freesail.agents import tools
from freesail.agents.agent import OFFICER
from freesail.combat.guns import battery_of
from tests.test_knowledge import _officer_seated
import tests.test_engage_answered_153 as T
from tests.test_sail_by_name import sails_about
# asked which she is, then answering as bidden, through the whole door; and the nearer where asked
for about,told,first,ans in ((T.TWO_FRENCH,"lay her aboard","lay her aboard",("the nearer","the farther","the corvette")),(None,"engage the brig","engage the brig",("the nearer","the farther"))):
  for a in ans:
    w=sails_about(about) if about else sails_about();h=_officer_seated(w);w.run(5);w.submit("tell the officer of the watch to "+told)
    q=str(tools.call(w,OFFICER,"submit_order",{"text":first}))[:330]
    o=(f"lay her aboard: {a}" if "aboard" in told else f"engage {a} to starboard")
    print(told,"| Q",q,"|",o,tools.told_order(w,OFFICER,o),"|",str(tools.call(w,OFFICER,"submit_order",{"text":o}))[:230],"|",battery_of(w.ship).target)
