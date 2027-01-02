"""V73: every ship's sails, spars and lines as the game reads them, and a run of each, hashed; the same on two trees. From a tree's root."""
import sys,hashlib,json; sys.path[:0]=["."]
from dataclasses import asdict
from pathlib import Path
from datetime import datetime
from freesail.ship.loader import load_spec
from freesail.api.session import make_world
from freesail.core.world import Scenario
H=lambda o: hashlib.sha256(json.dumps(o,sort_keys=True,default=str).encode()).hexdigest()[:10]
for f in sorted(Path("data/ships").glob("*.yaml")):
    try: s=load_spec(str(f))
    except Exception as e: print(f.stem,"no spec",type(e).__name__); continue
    spars=[]
    for x in s.spars:
        d=asdict(x); d.pop("channel",None); spars.append(d)
    a=[H([asdict(x) for x in s.sails]),H(spars),H([asdict(x) for x in s.lines])]
    try:
        w=make_world(7,str(f),Scenario(wind_speed_kn=16,region="channel-west",position={"lat_deg":49.0,"lon_deg":-7.0},start_time=datetime(1805,6,14,10,0)))
        w.submit("set plain sail"); w.run(600); w.submit("trim for close hauled"); w.submit("full and by"); w.run(600)
        sh=w.ship; p=sh.position if hasattr(sh,"position") else w.position
        r=H([repr(w.position),repr(sh.heading),repr(getattr(sh,"heel",None)),repr(getattr(sh,"speed",None)),str(sorted((k,repr(getattr(v,'state',None)),repr(getattr(v,'sheet_angle',None))) for k,v in sh.sails.items()))])
    except Exception as e: r=type(e).__name__
    print(f.stem,*a,r,flush=True)
