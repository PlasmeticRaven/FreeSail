# ruff: noqa
"""A night signal's gun from a blank, by orders: what it costs, and what a stranger's captain makes of it. python guns.py (cwd a tree)"""
from night import sea, lines
from freesail.combat.guns import battery_of
from freesail.world import relations as REL
def tally(w):
    m=battery_of(w.ship).magazine if hasattr(battery_of(w.ship),"magazine") else None; mag=getattr(w.ship,"magazine",None) or m or (w.ship.extra or {}).get("magazine"); lo={}
    for g in w.ship.guns.values(): lo[str(getattr(g.loaded,"value",g.loaded))]=lo.get(str(getattr(g.loaded,"value",g.loaded)),0)+1
    return {"powder lb":round(float(mag.powder_lb),1) if mag is not None else None,"filled":sum(getattr(mag,"cartridges",{}).values()) if isinstance(getattr(mag,"cartridges",None),dict) else None,"loaded":lo,"cast loose":sum(g.cast_loose for g in w.ship.guns.values())}
for how in ("nobody loads: the guns as they load themselves","load with blank cartridge first"):
    w,v,c=sea(1.5,nation="france",name="Didon",kind="frigate"); w.submit("hoist the stern lantern"); c.submit("hoist the stern lantern"); print("==",how)
    for o in ["beat to quarters","cast loose the guns"]: print("  ",o,"->",w.submit(o).text[:110])
    if how.startswith("load"): print("   load ->",w.submit("load with blank cartridge").text[:200])
    w.run(1200); print("  ",tally(w)); a=tally(w); s0=c.captain.state; n=len(w.log); nc=len(c.log)
    print("  ",w.submit("make the signal to tack").text[:120]); w.run(400); print("  ",*lines(w.log,n),sep="\n     "); print("   after",tally(w))
    print("   the Frenchman:",s0,"->",c.captain.state,"| fired-on record:",dict(getattr(w,"_fired_on",None) or w.__dict__.get("_fired_on") or {}),[ (e.kind,e.text[:140]) for e in list(c.log)[nc:] if any(x in e.text.lower() for x in("gun","shot","fire","signal","quarters"))][:8]); 
    r=[e for e in list(w.log)[n:] if e.kind.startswith("action")]; print("   action lines ours:",[e.text[:90] for e in r][:4])
