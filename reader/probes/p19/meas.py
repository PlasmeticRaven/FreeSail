from lib import *
from playwright.sync_api import sync_playwright
import pathlib
pw=sync_playwright().start(); br=pw.chromium.launch(executable_path='/opt/pw-browsers/chromium'); pg=br.new_page(); pg.goto("about:blank")
for f in ("util.js","projection.js"): 
    pg.add_script_tag(path="client/"+f) if pathlib.Path("client/"+f).exists() else print("no",f)
def stand(graph,poop=False): return pg.evaluate("([g,p])=>window.Projection.deckStand(g,p)",[graph,poop])
def predict(req,s,z=0.,glass=None):
    a=req["aim"]; g=[1,8,20][a["glass"]]; st=stand(req["ship"]); e=np.array(st["at"]); t=math.radians(a["turn_deg"]); rise=0.
    if a.get("target"):
        st=stand(req["ship"],math.cos(t)<0); e=np.array([st["at"][0],math.sin(t)*max(st["half"]-.6,0),st["at"][2]]); x=a["target"]["dist_m"]*math.cos(t)-e[0]; y=a["target"]["dist_m"]*math.sin(t)-e[1]; t=math.atan2(y,x); rise=math.atan2(a["target"]["high_m"]/2-e[2],math.hypot(x,y))
    F=np.array([math.cos(t)*math.cos(rise),math.sin(t)*math.cos(rise),math.sin(rise)]); R=np.array([-math.sin(t),math.cos(t),0]); U=np.cross(F,R); U=U if U[2]>0 else -U
    q=np.array([s["at"][0],s["at"][1],z])-e; f=345/math.tan(math.radians(22.5))*g; d=q@F
    # the horizon by the globe with the usual bending of the light
    dip=math.sqrt(2*e[2]/(6371000*7/6)); h=30+345+f*math.tan(dip+rise) if abs(rise)<.3 else None
    return 640+f*(q@R)/d,375-f*(q@U)/d,h,e
if __name__=="__main__":
    print("true | seen: middle x predicted / seen; top; bottom; horizon")
    for dist in map(float,sys.argv[1].split(",")):
        for rel in map(float,sys.argv[2].split(",")):
            w=world(pos=(37.0,-0.5)); put(w,"frigate","britain",at(w,90+rel,dist),"patrolling off Cartagena within 5 miles"); w.run(60)
            for gl in ("none","low","high"):
                face=None
                m=ask(w,"0",deck=True)
                if isinstance(m,str): print(m); break
                ss=m[1]["snapshot"]["ships"]
                if not ss: print(dist,rel,"not in sight"); break
                b=math.degrees(math.atan2(ss[0]["at"][1],ss[0]["at"][0])); off={"none":7,"low":1,"high":.4}[gl]
                pic,req=ask(w,"%.2f"%((b+off)%360),deck=True,glass=gl); s=req["snapshot"]["ships"][0]
                g=draw(req); g0=draw(without(req)); D=np.abs(g["img"][30:]-g0["img"][30:]).max(2)>6; ys,xs=np.nonzero(D)
                x,y,h,e=predict(req,s); f=345/math.tan(math.radians(22.5))*[1,8,20][req["aim"]["glass"]]
                col=g0["img"][30:,5:15].mean((1,2))
                print("%5.0f m rel %6.1f glass %-4s range %.0f"%(dist,b,gl,s["range_m"]),"x %.0f"%x,"waterline y %.0f"%y,"horizon y %.0f"%h,"| seen",("x %.0f..%.0f y %.0f..%.0f"%(xs.min(),xs.max(),ys.min()+30,ys.max()+30)) if len(xs) else "NOTHING","| masthead by angle %.0f px, seen %s"%(f*48/s["range_m"],ys.max()-ys.min() if len(ys) else None),"in_frame",g["record"]["gl"]["in_frame"],flush=True)
