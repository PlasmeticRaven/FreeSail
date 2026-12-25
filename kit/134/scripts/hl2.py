import sys, json, random
from multiprocessing import Pool
sys.path.insert(0,"/scratch")
import hl
from hl import *
def mended(pl,s,e,marks,why):
    """cut at the first mark tried before; then, where the plan crosses the land, the longest run of its marks that does not"""
    seen=[]; 
    for m in marks:
        if m[0] in [q[0] for q in seen]: break
        seen.append(m)
    if why!="clear" and crosses(pl.world,s,seen,e):
        for k in range(len(seen)-1,-1,-1):
            if not crosses(pl.world,s,seen[:k],e): return seen[:k],"cut to %d of %d"%(k,len(seen))
    return seen,"as it was" if len(seen)==len(marks) else "cycle cut"
def rock(ch,s,marks,e):
    a=s
    for b in [m[1] for m in marks]+[e]:
        for f,off,cr in ch.line_passes(a,b,units.CABLE):
            if cr: return f.name
        a=b
    return ""
def one(seed):
    w=hl.W["w"]; pl=C.Planner(w); r=random.Random(1000+seed); a,b,c,d=hl.W["b"]; out=[]
    def pt(l,o):
        while True:
            p=Position(round(r.uniform(a,b),2),round(r.uniform(c,d),2))
            try:
                if sea(w.chart,p,l,o): return p
            except Exception: pass
    for _ in range(60):
        s,e=pt(20,3*NM),pt(5,300)
        if pl.clear(s,e): out.append(None); continue
        m,why,cyc=trace(pl,s,e); n,how=mended(pl,s,e,m,why)
        out.append(((s.lat_deg,s.lon_deg),(e.lat_deg,e.lon_deg),why,cyc,bool(crosses(w,s,m,e)),bool(crosses(w,s,n,e)),[q[0] for q in m],[q[0] for q in n],how,rock(w.chart,s,m,e),rock(w.chart,s,n,e)))
    return out
if __name__=="__main__":
    from collections import Counter
    for reg in sys.argv[2:]:
        with Pool(4,initializer=init,initargs=(reg,)) as p: rows=[x for o in p.imap_unordered(one,range(int(sys.argv[1]))) for x in o]
        bl=[r for r in rows if r]
        print("==",reg,"lines",len(rows),"blocked",len(bl)); print("  old cross",sum(r[4] for r in bl),"new cross",sum(r[5] for r in bl),"clear made crossing",sum((not r[4]) and r[5] for r in bl),"cycles",sum(r[3] for r in bl),"cycles off the land",sum(r[3] and not r[4] for r in bl))
        ch=[r for r in bl if r[6]!=r[7]]; print("  plans changed",len(ch),Counter((r[2],"cycle" if r[3] else "-","was crossing" if r[4] else "was clear","now crossing" if r[5] else "now clear") for r in ch)); print("  now clear, touching a charted danger's cable:",sum(bool(r[10]) for r in ch if not r[5]),"of",sum(not r[5] for r in ch), "of which had none before", sum(bool(r[10]) and not r[9] for r in ch if not r[5]))
        for r in [r for r in ch if r[3] and not r[5]][:4]+[r for r in ch if not r[5] and not r[3]][:3]: print("   ",r)
        json.dump(bl,open(f"/scratch/mend_{reg}.json","w"))
