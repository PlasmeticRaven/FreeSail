"""Fault 353, question 4: an officer's questions asked without the deck, saved, and opened by three
roads. usage: p37d.py make <dir> | load <dir>"""
from s29 import *
from s29 import _brig_alongside
from freesail.agents import tools as T
def outs(w): return [(e.tick,e.kind,e.text[:110]) for h in w.hulls.values() for e in h.log.all() if e.kind in("agent.refused","query.reading","order.rejected")]
def results(w):
    return [str(r)[:110] for _,a in harnesses_of(w) for t in a.transcript for r in [json.dumps(t,default=str)] if "where am i" in r.lower() or "topsail" in r]
QS=["where am i","the wind","the booms","the fore topsail","set the royals","go to the gunroom","the reckoning","the true wind"]
d=Path(sys.argv[2])
if sys.argv[1]=="make":
    d.mkdir(exist_ok=True); w,b,x=_brig_alongside()
    h=seat(w.first_hull,do=[("",q) for q in QS],name="ONE",every=30); w.run(500)
    for o in outs(w): print("  ",o)
    replay.save_to_file(w,d/"q.json"); (d/"q.state").write_text(json.dumps([st(w),outs(w)]))
else:
    J=lambda x:json.loads(json.dumps(x)); data=json.loads((d/"q.json").read_text()); a,o=json.loads((d/"q.state").read_text())
    def show2(tag,g,words):
        A=J(st(g)); print("==",tag,"game", "SAME" if A==a else [k for k in a if A.get(k)!=a[k]],"| the questions' lines","same" if J(outs(g))==o else "differ"); print("     says:",[x[:420] for x in words])
        if J(outs(g))!=o:
            for p,q in zip(o+[None]*9,J(outs(g))+[None]*9):
                if p!=q: print("       play  ",p,"\n       replay",q); break
        return g
    for tag,strip,other in (("checkpoint",0,0),("replay, this build's",1,0),("another build's save, by its acts",1,1)):
        q=Path(tempfile.mkdtemp())/"q.json"
        dd=dict(data)
        if other: B={"name":"another","rules":"0000aaaa1111bbbb"}; dd|={"build":B,"builds":[B]}
        q.write_text(json.dumps(dd))
        if not strip: q.with_suffix(".checkpoint").write_bytes((d/"q.checkpoint").read_bytes())
        for anyway in ((False,) if not other else (False,True)):
            try:
                g,r=replay.load_report(q,ship_factory,replay_anyway=anyway) if anyway else replay.load_report(q,ship_factory)
                show2(f"{tag} anyway={anyway} [{r.how},{r.road}]",g,r.words); g2=replay.replay(J(g.save()),ship_factory); print("     saved again and replayed: log","same" if st(g2)==st(g) else "DIFFERS")
            except Exception as e: print("==",tag,"STOPS",type(e).__name__,str(e)[:300])
    for road in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
        g=replay.replay(J(data),ship_factory,road=road); show2("forced "+road,g,replay.parting_words(data,g,None))
