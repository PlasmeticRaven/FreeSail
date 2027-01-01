#!/usr/bin/env python3
"""Ships under their own captains coming in upon a port, watched: what each did, by her own log. It only sails and prints.
   port.py SCENE [seed]   env H=hours"""
import io, os, re, sys, tempfile, json, collections
sys.path.insert(0, os.getcwd()); sys.path.insert(0, "reader/play")
import fight as F
NAT={"brest":"france","falmouth":"britain","mahon":"spain","plymouth":"britain","palma":"spain","torbay":"britain"}
SC={ # port, intent words, start, wind from, knots, start time, region-line, others
 "br-sw":("brest","Brest",(48.2633,-4.85),225,15,"06:00"), "br-w":("brest","Brest",(48.2633,-4.85),270,15,"09:00"), "br-far":("brest","Brest",(48.15,-5.15),240,14,"05:00"),
 "fa-sw":("falmouth","Falmouth",(49.93,-5.05),225,14,"06:00"), "fa-e":("falmouth","Falmouth",(49.95,-4.90),100,12,"08:00"),
 "ma-s":("port-mahon","Port Mahon",(39.75,4.45),200,13,"07:00"), "ma-w":("port-mahon","Port Mahon",(39.80,4.55),170,12,"09:00"),
 "pl-sw":("plymouth","Plymouth",(50.17,-4.35),225,14,"06:00"), "pa-s":("palma","Palma",(39.30,2.55),200,12,"08:00"),
}
SC.update({"co-brig":("plymouth","Plymouth",(49.88,-5.25),250,13,"07:00"),"co-cut":("plymouth","Plymouth",(49.88,-5.25),300,11,"07:00"),"co-up":("falmouth","Falmouth",(50.17,-4.20),80,12,"07:00")})
SHIP={"co-brig":"merchant-brig","co-cut":"cutter","co-up":"merchant-brig"}
def yaml(sc):
    port,w,(la,lo),frm,kn,at=SC[sc.split("+")[0]]; alone="+" not in sc; f=SHIP.get(sc.split("+")[0],"frigate-36")
    t=_yaml(port,w,la,lo,frm,kn,at,sc).replace("frigate-36.yaml",f+".yaml")
    if alone: t=t[:t.index("standing_orders:")]
    return t
def _yaml(port,w,la,lo,frm,kn,at,sc):
    nat={"brest":"france","port-mahon":"spain","palma":"spain"}.get(port,"britain"); med=port in("port-mahon","palma")
    return f'''name: {sc}
seed: 7
start: 1805-06-14T{at}
position: {{lat_deg: {la}, lon_deg: {lo}}}
{"chart: atlantic-east" if med else "region: channel-west"}
nation: {nat}
ship: {{file: data/ships/frigate-36.yaml, name: Flag, heading_deg: 45, speed_kn: 5, glass: true}}
intent: bound for {w}
wind: {{from_deg: {frm}, knots: {kn}, gustiness: 0.0, variability: 0.0}}
papers:
  chart: {{year: 1804}}
  almanac: 1805
people:
  - {{role: master, skill: 0.8}}
ports: [{port}]
standing_orders:
  - data/standing_orders/starter.orders
crewed: {{cap: 3}}
ships:
  - {{id: consort, description: brig-sloop, name: Consort, nation: {nat}, position: {{lat_deg: {la+.008:.4f}, lon_deg: {lo+.008:.4f}}}, goal: "bound for {w}", intent: "bound for {w}", colours: shown, heading_deg: 45}}
  - {{id: trader, description: merchant brig, name: Trader, nation: {nat}, position: {{lat_deg: {la-.006:.4f}, lon_deg: {lo+.010:.4f}}}, goal: "bound for {w}", intent: "bound for {w}", colours: shown, heading_deg: 45}}
world_orders:
  - {{at: 1805-06-14T{at}, order: 'ship "Consort": crewed'}}
  - {{at: 1805-06-14T{at}, order: 'ship "Trader": crewed'}}
'''
KEY=re.compile(r"Fixed by|Took the bearing|bearing of|By the (deep|mark)|fathom|Hove the lead|No bottom|Let go|[Aa]nchor|brought up|pilot|took the ground|taken the ground|struck|shape|Shaped|Lost|lost|Close ahead|Land ahead|Land close|reef|short(en)? sail|on passage|beating|in port|heave to|Hove to")
def what(e):
    t=e.text
    if "taking a bearing" in t or "taking a fix" in t: return None
    if t.startswith("Fixed by"): return "fix"
    if "earing taken" in t or re.search(r"^(The )?.* bears ",t) or e.kind in("nav.bearing",): return "bearing"
    return None
def run(sc, seed=None, hours=8):
    p=f"reader/play/p-{sc}.yaml"; open(p,"w").write(yaml(sc)); w=F.begin("p-"+sc, seed); n=0
    while n<hours*3600:
        w.run(600); n+=600
        if all(any(e.kind in("ship.anchored","ship.lost","ship.foundered") for e in h.log) for h in w.hulls.values() if ":" not in str(h.id)): w.run(900); break
    return w
def gaps(h, kind, end):
    k=[e.tick for e in h.log if e.kind==kind and e.tick<=end]; g=[0]+k+[end]; return len(k), max(b-a for a,b in zip(g,g[1:]))//60
FIX=re.compile(r"^Fixed by|^Fix "); BRG=re.compile(r"[Bb]earing (of|taken)|bears"); LEAD=re.compile(r"[Bb]y the (deep|mark)|[Nn]o bottom|fathoms.*(sand|mud|rock|shell|gravel|ground)|[Hh]ove the (hand |deep-sea )?lead|\bsound")
if __name__=="__main__":
    sc=sys.argv[1]; w=run(sc, int(sys.argv[2]) if len(sys.argv)>2 and sys.argv[2] else None, float(os.environ.get("H","8")))
    for hid,h in w.hulls.items():
        if ":" in str(hid): continue
        k=collections.Counter(e.kind for e in h.log); so=collections.Counter(m[1] for e in h.log if (m:=re.match(r"By standing order '([^']+)'",e.text)))
        end=next((e.tick for e in h.log if e.kind in("ship.anchored","ship.lost")), w.clock.tick)
        st=[(e.tick,re.search(r": ([a-z ]+?)[ ,(]*\(?",e.text)[1][:26]) for e in h.log if e.kind=="captain.state"]
        gr=[(e.tick,e.kind,e.text[:110]) for e in h.log if re.search(r"ground|ship.lost|founder|ship.anchored",e.kind)][:6]
        print(f"=={sc} {h.ship.name} to tick {end} of {w.clock.tick} | (count, longest gap in minutes) fixes {gaps(h,'reckoning.fix',end)} bearings {gaps(h,'bearing.taken',end)} casts {gaps(h,'sounding',end)} trims {gaps(h,'sail.trimmed',end)} | states {len(st)} {[s for s in st[:3]]}..{st[-2:]}")
        print("   fired:",dict(so)); print("   ends:",gr)
        if os.environ.get("KINDS"): print("  ",dict(k))
        if os.environ.get("LOG"):
            import json; open(os.environ["LOG"]+f"{sc}-{h.ship.name}.log","w").write("\n".join(f"{e.tick} {e.kind} | {e.text[:240]}" for e in h.log))
