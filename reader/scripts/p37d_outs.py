def outs(w): return [(e.tick,e.kind,e.text[:110]) for h in w.hulls.values() for e in h.log.all() if e.kind in("agent.refused","query.reading","order.rejected")]
