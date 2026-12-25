# the edge of the mark: what is said against what is drawn. python edge.py CASE...
from meas import *
from freesail.ui.painter import _about
from freesail.api import viewer_ships as VS
def look(tag,w,face,n8=True,**a):
    m=ask(w,face,**a)
    if isinstance(m,str): return print(tag,m)
    pic,req=m; g=draw(req); g0=draw(without(req)); D=np.abs(g["img"][30:]-g0["img"][30:]).max(2); fr=g["record"]["gl"]["in_frame"]; ys,xs=np.nonzero(D>=8)
    print(tag,face,a.get("glass","-"),"range",[round(s["range_m"]) for s in req["snapshot"]["ships"]][:4],"| px by 8+",len(xs),"greatest",int(D.max()),"box",(xs.max()-xs.min()+1,ys.max()-ys.min()+1) if len(xs) else None,"|",_about(fr,bool(a.get("deck")),VS.how_many_in_sight(w)),"| strong",fr.get("strong"),"| %.1f s"%g["wall"],flush=True); save(g,"e_"+tag.replace(" ","_")); return g,req
def one(d,rel=40,kind="frigate",ship="frigate-36",hour=12,h=130,**k):
    w=world(ship=ship,pos=(37.0,-0.5),hour=hour,**k); put(w,kind,"france",at(w,90+rel,d),"patrolling off Cartagena within 5 miles",name="Fly"); w.run(60); return w
def brg(w):
    s=ask(w,"0",deck=True)[1]["snapshot"]["ships"][0]; return math.degrees(math.atan2(s["at"][1],s["at"][0]))
for c in sys.argv[1:] if __name__=="__main__" else []:
    if c=="eye":
        for d in (1500,2000,2500,3000,3500,4500): w=one(d); look("eye%d"%d,w,"%.1f"%(brg(w)+6),deck=True)
    if c=="low":
        for d in (9000,11000,13000,15000): w=one(d); look("low%d"%d,w,"%.1f"%(brg(w)+1),deck=True,glass="low")
    if c=="high":
        for d in (13000,15000,16500): w=one(d); look("high%d"%d,w,"%.1f"%(brg(w)+.4),deck=True,glass="high")
    if c=="cutter":
        for d in (900,1200,1600): w=one(d,kind="cutter"); look("cut%d"%d,w,"%.1f"%(brg(w)+6),deck=True)
    if c=="part":   # her middle just out of the frame, much of her in it
        w=one(900); b=brg(w)
        for off in (1.9,2.3,2.7): look("part%.1f"%off,w,"%.2f"%((b+off)%360),deck=True,glass="high")
        w=one(700); b=brg(w); look("partlow",w,"%.2f"%((b+5.6)%360),deck=True,glass="low")
    if c=="behind":   # one ship behind another
        w=world(pos=(37.0,-0.5)); put(w,"seventy-four","britain",at(w,130,700),"patrolling off Cartagena within 5 miles",name="Near"); put(w,"cutter","britain",at(w,130,1500),"patrolling off Cartagena within 5 miles",name="Far"); w.run(60)
        for gl in ("none","low","high"):
            s=ask(w,"0",deck=True)[1]["snapshot"]["ships"][-1]; look("behind",w,"%.2f"%math.degrees(math.atan2(s["at"][1],s["at"][0])),deck=True,glass=gl)
    if c=="night": w=one(800,hour=0); look("night",w,"%.1f"%(brg(w)+5),deck=True); w=one(1400,hour=0); look("night2",w,"44",deck=True)
