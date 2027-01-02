"""Package 154 by play: sails that go behind a head and come out. land.py SCENE [hours]; run in the tree to be tried. Sails and prints."""
import os,sys,math; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"reader/play")
import fight as F
from freesail.world.geo import bearing_and_distance as bd, Position
from freesail.api import sail_keys as K
def yml(pos,wind,ships,head=90,start="1805-06-12T10:00",orders=("heave to",),ship="frigate-36",nation="britain",extra="",ports="falmouth, plymouth, brest"):
    L=[f"name: land",f"seed: 7",f"start: {start}",f"position: {{lat_deg: {pos[0]}, lon_deg: {pos[1]}}}","region: channel-west",f"nation: {nation}",f"ship: {{file: data/ships/{ship}.yaml, name: Amazon, heading_deg: {head}, speed_kn: 3, glass: true}}",f"wind: {{from_deg: {wind[0]}, knots: {wind[1]}, gustiness: 0.0, variability: 0.0}}","papers:\n  chart: {year: 1804}\n  almanac: 1805",f"ports: [{ports}]","people:\n  - {role: captain, name: Captain Bowen}\n  - {role: master, skill: 0.8}","ships:"]
    for s in ships:
        n,what,nat,at,goal,intent,h=s[:7]; L.append(f'  - {{id: {n.lower()}, description: {what}, name: "{n}", nation: {nat}, position: {{lat_deg: {at[0]}, lon_deg: {at[1]}}}, goal: "{goal}", intent: "{intent}", colours: shown, heading_deg: {h}{s[7] if len(s)>7 else ""}}}')
    return "\n".join(L)+"\n"+extra+"orders:\n"+"".join(f"  - {o}\n" for o in orders)
def begin(n,*a,**k): open(f"reader/play/L-{n}.yaml","w").write(yml(*a,**k)); return F.begin("L-"+n)
def key(w,name):
    v=next((v for v in F.sails(w) if v.name==name),None)
    try: return K.key_of(w,str(v.id)) if v is not None else None
    except Exception as e: return type(e).__name__
def say(w,*ts):
    for t in ts: e=w.submit(t); print("   >",w.clock.tick,t,"->",("REFUSED " if e.kind=="order.rejected" else "")+F.re.sub(r"^Order not carried out \(.*?\): ","",e.text)[:330])
def where(w): return " ; ".join(f"{v.name} {bd(w.position,v.position)[1]/1852:.1f} nm {bd(w.position,v.position)[0]:.0f}°" for v in F.sails(w) if "pilot" not in v.name.lower())
class Log:
    KEY=("lookout.sail","lookout.sight","lookout.made","lookout.key","chase","signal","lookout.light","helm.set","nav.chase","squadron","prize","boat","captain.state","lookout.ident","lookout.colours")
    def __init__(s,w,skip=("pilot",),every=True): s.w=w; s.n=len(w.players.log); s.skip=skip
    def show(s,pre="      "):
        L=s.w.players.log
        for e in L[s.n:]:
            if any(e.kind.startswith(k) for k in s.KEY) and not any(x in e.text.lower() for x in s.skip): print(pre,e.tick,e.kind,"|",e.text[:210])
        s.n=len(L)
def run(w,secs,step=60,on=None):
    l=Log(w)
    for _ in range(0,secs,step):
        w.run(step); l.show()
        if on: on(w)
FR="frigate"; 
SC={
"lizard":lambda:begin("lizard",(49.965,-5.28),(270,14),[("Nancy","merchant brig","britain",(49.945,-5.275),"bound for Falmouth","bound for Falmouth",90),("Gloire","frigate","france",(49.95,-5.05),"cruising off the Lizard within 10 miles","cruise for prizes off the Lizard within 10 miles",270)]),
"falmouth":lambda:begin("falmouth",(50.155,-5.035),(250,12),[("Nancy","merchant brig","britain",(50.10,-5.06),"bound for Plymouth","bound for Plymouth",70),("Swift","cutter","britain",(50.16,-4.90),"bound for Falmouth","bound for Falmouth",250)],orders=("let go the best bower",)),
"plymouth":lambda:begin("plymouth",(50.345,-4.15),(240,12),[("Nancy","merchant brig","britain",(50.27,-4.25),"bound for Plymouth","bound for Plymouth",60),("Juno","frigate","britain",(50.31,-4.17),"bound for Falmouth","bound for Falmouth",230)],orders=("let go the best bower",)),
}
if __name__=="__main__":
    n=sys.argv[1]; h=float(sys.argv[2]) if len(sys.argv)>2 else 3; w=SC[n](); print("==",n,where(w)); names=[v.name for v in F.sails(w)]; last={}
    def on(w):
        for v in F.sails(w):
            if "pilot" in v.name.lower(): continue
            k=key(w,v.name)
            if last.get(v.name)!=k: print("       key",w.clock.tick,v.name,last.get(v.name),"->",k); last[v.name]=k
        if w.clock.tick%3600==0: print("   ..",w.clock.tick,where(w))
    run(w,int(h*3600),on=on); print("end",where(w))
