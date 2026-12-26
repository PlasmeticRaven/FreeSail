# the least mend, tried from outside: a line that an order brought is written BEFORE that order's own line, so the order is looked for from the line on; the inputs decide
from freesail.world import reports as R
def _came_first(root,h,e,hull,word):
    def given(ship,line):
        now=[x for x in ship.log if x.tick==line.tick]; i=next(i for i,x in enumerate(now) if x is line)
        own=lambda x: R._plain(str((x.data or {}).get('order') or ''))
        k=next((k for k in range(i,len(now)) if own(now[k])),None)
        if k is None: 
            if line.kind!='agent.told': return None
            w=R._plain(str((line.data or {}).get('words') or '')); at=[n for n,x in enumerate(root.inputs) if x.get('tick')==line.tick and R._plain(str(x.get('order') or '')).endswith(w)]
            return at[0] if at else None
        o=own(now[k]); nth=sum(1 for x in now[:k] if own(x)==o); at=[n for n,x in enumerate(root.inputs) if x.get('tick')==line.tick and R._plain(str(x.get('order') or ''))==o and x.get('ship') in(None,str(ship.id))]
        return at[min(nth,len(at)-1)] if at else None
    if e.kind!='boat.away': return True
    a,b=given(h,e),given(hull,word); return a is not None and b is not None and a<b
R._came_first=_came_first
