"""V49: the saves of play.py replayed on this tree by the transcript, by the acts, and opened as a player opens them. `check.py DIR [names]`."""
import sys, json
from pathlib import Path
from freesail.core import replay
from freesail.api.session import ship_factory
d=Path(sys.argv[1]); only=sys.argv[2:]
def first(a,b):
    for k,(x,y) in enumerate(zip(a,b)):
        if x!=y: return f"line {k} tick {x[0]}: play {x[1]} [{x[2][:60]}] | replay {y[1]} [{y[2][:60]}]"
    return f"lengths {len(a)} {len(b)}" if len(a)!=len(b) else "same lines"
for f in sorted(d.glob("*.play")):
    if only and f.stem[0] not in only: continue
    p=json.loads(f.read_text()); out=[]
    for road in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        try:
            w=replay.replay(json.loads(json.dumps(p["save"])),ship_factory,road=road); same=w.log.digest()==p["digest"]; log=[[e.tick,e.kind,e.text] for e in w.log.all()]
            crews={v.id:v.crew.log.digest() for v in w.vessels.vessels if v.crew is not None}; cs=crews==p["crews"]
            ch="" if same else (" SAME LINES, ANOTHER ORDER" if sorted(map(str,log))==sorted(map(str,p["log"])) else " OTHER LINES")
            out.append(f"{road}: {'agrees' if same else 'PARTS'+ch+': '+first(p['log'],log)}{'' if cs else ' | ANOTHER SHIP LOG PARTS'}")
        except Exception as e: out.append(f"{road}: RAISED {type(e).__name__}: {str(e)[:160]}")
    try: g,r=replay.load_report(f.with_suffix(".json"),ship_factory); out.append(f"opened by {r.how}, {'agrees' if g.log.digest()==p['digest'] else 'PARTS'}; said {[x[:150] for x in r.words]}")
    except Exception as e: out.append(f"opened: RAISED {type(e).__name__} {str(e)[:160]}")
    print(f.stem,*out,sep="\n    ",flush=True)
