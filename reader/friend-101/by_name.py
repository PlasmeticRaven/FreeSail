import os,sys
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
from freesail.agents import tools
from freesail.agents.agent import OFFICER
from freesail.combat.guns import battery_of
from tests.test_knowledge import _officer_seated
from tests.test_sail_by_name import sails_about
F=("raven","Raven","brig-sloop","france",45.0,0.30);B=("swift","Swift","brig-sloop","britain",180.0,0.40)
for told,saids in (("engage the British brig-sloop",("engage the Swift to starboard","engage the British brig-sloop to starboard","engage the brig-sloop on the starboard quarter to starboard")),("engage the French brig-sloop",("engage the Raven to starboard","engage the nearer to starboard","engage the farther to starboard")),("engage the brig-sloop",("engage the brig-sloop on the starboard quarter to starboard",))):
  for s in saids:
    w=sails_about((F,B));h=_officer_seated(w);[w.submit(x) for x in("beat to quarters","clear for action")];w.run(900);w.submit("tell the officer of the watch to "+told)
    print(told,"|",s,"|",tools.told_order(w,OFFICER,s),tools.told_order(w,OFFICER,s),"|",str(tools.call(w,OFFICER,"submit_order",{"text":s}))[:200],"|",battery_of(w.ship).target)
