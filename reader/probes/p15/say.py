from meas import *
from freesail.ui.painter import _about
def go(tag,w,facing="",**aim):
    m=ask(w,facing,**aim)
    if isinstance(m,str): return print(tag,m)
    pic,req=m; g=draw(req); g0=draw(without(req)); D=np.abs(g["img"][30:]-g0["img"][30:]).max(2); save(g,"say_"+tag)
    print(tag,"|",pic.facing,"|",_about(g["record"]["gl"]["in_frame"],bool(aim.get("deck"))),"| ranges",[s["range_m"] for s in req["snapshot"]["ships"]],"| pixels hers over 2/6",int((D>2).sum()),int((D>6).sum()),flush=True)
def one(dist,rel,kind="frigate",orders=(),**k):
    w=world(pos=(37.0,-0.5),**k); put(w,kind,"france",at(w,90+rel,dist),"patrolling off Cartagena within 5 miles",name="Fly")
    for o in orders: print("  order",w.submit(o).kind)
    w.run(300 if orders else 60); return w
if __name__=="__main__":
    w=one(24000,40); go("24km_deck",w,deck=True,focused_on="the sail"); go("24km_orbit",w,focused_on="the sail"); go("24km_eye",w,"40",deck=True)
    w=one(18000,40); go("18km_deck",w,deck=True,focused_on="the sail"); go("18km_eye",w,"40",deck=True); go("18km_orbit",w,"220")
    w=one(1500,0,orders=("make all plain sail",)); go("ahead_deck",w,deck=True,focused_on="the frigate"); go("ahead_eye",w,"0",deck=True); go("ahead_orbit",w,"180"); go("ahead_orbfoc",w,focused_on="the frigate")
