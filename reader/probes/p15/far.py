from meas import *
def case(tag,dist,rel,gl="high",kind="frigate",off=.4,**k):
    w=world(pos=k.pop("pos",(37.0,-0.5)),**k); ve=put(w,kind,"france",at(w,90+rel,dist),"patrolling off Cartagena within 5 miles",name="Fly"); w.run(60)
    m=ask(w,"0",deck=True)
    if isinstance(m,str): return print(tag,m)
    ss=m[1]["snapshot"]["ships"]
    if not ss: return print(tag,"NOT in sight")
    b=math.degrees(math.atan2(ss[0]["at"][1],ss[0]["at"][0])); out=[]
    for G in gl.split(","):
        pic,req=ask(w,"%.2f"%((b+off)%360),deck=True,glass=G); s=req["snapshot"]["ships"][0]; g=draw(req); g0=draw(without(req)); D=np.abs(g["img"][30:]-g0["img"][30:]).max(2); n=[int((D>t).sum()) for t in (2,6,20)]; ys,xs=np.nonzero(D>2)
        x,y,h,e=predict(req,s); save(g,"far_%s_%s"%(tag.replace(" ","_"),G))
        print(tag,G,"range %.0f"%s["range_m"],"made out",s["made_out"],"sun",round((req["snapshot"].get("sun") or {}).get("altitude_deg",0),1),"| predicted x %.0f water %.0f horizon %.0f"%(x,y,h),"| seen",(xs.min(),xs.max(),ys.min()+30,ys.max()+30) if len(xs) else "NOTHING","px over 2/6/20",n,"| says:",pic.about,"| bytes",g["bytes"],"%.1fs"%g["wall"],flush=True)
    print("   lookout:",[ (x.get("text") or x.get("words") or str(x))[:160] for x in (w.readings["strangers"] or {}).get("items",[])][:1])
if __name__=="__main__":
    for i in sys.argv[1:]:
        {"9km":lambda:case("9km",9000,40),"13km":lambda:case("13km",13000,40),"18km":lambda:case("18km",18000,40),"24km":lambda:case("24km",24000,40),
         "night":lambda:case("night",2000,40,"none,high",hour=0),"night5":lambda:case("night5",800,40,"none,high",hour=0),"fog":lambda:case("fog",1500,40,"none,high",visibility_nm=1.0),"fog2":lambda:case("fog2",1700,40,"none,high",visibility_nm=.9)}[i]()
