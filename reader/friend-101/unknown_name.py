import os,sys
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
from freesail.agents import tools
from freesail.agents.agent import OFFICER
from freesail.combat.guns import battery_of
from tests.test_knowledge import _officer_seated
from tests.test_sail_by_name import sails_about
from freesail.world import leave
F=("raven","Raven","brig-sloop","france",45.0,0.30);B=("swift","Swift","brig-sloop","britain",180.0,0.40)
def go(told,name,wait,cl):
    w=sails_about((F,B));h=_officer_seated(w)
    if cl:[w.submit(x) for x in("beat to quarters","clear for action")]
    w.run(wait);w.submit("tell the officer of the watch to "+told);s=f"engage the {name} to starboard"
    print(told,name,wait,cl,"told_order",tools.told_order(w,OFFICER,s),"judge",tools.judge(w,OFFICER,s)[1:][1] or "REFUSED","mbm",w.lookout.may_be_meant("the "+name,w))
    print("   captain's own:",w.submit(s).text[:200])
    return w
go("engage the French brig-sloop","Raven",900,1);go("engage the French brig-sloop","Raven",5,0);go("engage the British brig-sloop","Swift",5,0)
print("-----")
import traceback
o=tools.judge
def j(w,st,t,d=""):
    r=o(w,st,t,d);print("   JUDGE",repr(t),r[1:],[repr(x.text if hasattr(x,'text') else x)[:150] for x in __import__('freesail.world.reports',fromlist=['x']).leaves_of(w.ship,w.agents[OFFICER].agent)]);return r
tools.judge=j
for name in ("Raven","zebra"):
    w=sails_about((F,B));h=_officer_seated(w);w.run(5);w.submit("tell the officer of the watch to engage the French brig-sloop")
    print(name,str(tools.call(w,OFFICER,"submit_order",{"text":f"engage the {name} to starboard"}))[:200])
print("=====")
for cl,wait in ((0,900),(1,5),(1,900)):
    w=sails_about((F,B));h=_officer_seated(w)
    if cl:[w.submit(x) for x in("beat to quarters","clear for action")]
    w.run(wait);w.submit("tell the officer of the watch to engage the French brig-sloop")
    L=w.lookout; m=L.may_be_meant
    L.may_be_meant=lambda *a,**k:(lambda r:(print("     MBM",a[0],a[2:],k,r),r)[1])(m(*a,**k))
    print(cl,wait,str(tools.call(w,OFFICER,"submit_order",{"text":"engage the Raven to starboard"}))[:160])
