import os; exec(open(os.environ['S']+'/h/lib.py').read())
from tests.test_ports import CARRICK_ROAD, at_anchor_in
from freesail.world import crews as K
def port(names=('Lynx','Swift'),anchor=True,**kw):
    w=at_anchor_in(CARRICK_ROAD,cargo={"purse_pounds":10.0})
    w.record_driver("routine","driver.book","The book of standing orders begins empty.")
    for n,(la,lo) in zip(names,(("50 9.75 N","5 2.0 W"),("50 9.45 N","5 2.05 W"),("50 9.6 N","5 1.8 W"))):
        for x in (f'ship: a frigate "{n}" of Britain at {la} {lo}, bound for Falmouth',f'ship "{n}": intent bound for Falmouth'):
            e=w.world_order(x)
            if e.data.get('result')!='done': print('WO',x,e.text)
    w.run(61)
    for n in names:
        K.station_world(w,n); c=w.vessels.find(n).crew; c.people.captain
        if anchor:
            r=c.submit('let go the best bower',actor='the captain'); w.run(120)
    w.people.captain
    return w
def by(w): return {h.ship.name:h for h in H(w).values()}
def where(w):
    out=[]
    for s,p in caps(w).items():
        t='/'.join(str(x) for x in (p.where,p.port or '',p.ashore_at or '') if x)
        out.append(f"{s}'s: {nm(w,p.hull) if p.hull else 'NO SHIP'} {t}")
    return ' | '.join(out)
class Log:
    def __init__(s,w): s.w=w; s.n={str(k):len(h.log) for k,h in H(w).items()}
    def new(s,kinds=('person','boat','order.rej','moved','visit','waterman')):
        for k,h in H(s.w).items():
            L=list(h.log); i=s.n.get(str(k),0)
            for e in L[i:]:
                if any(x in e.kind for x in kinds) : print(f"      [{h.ship.name} {str(e.ship_time)[11:16]}] {e.kind}: {e.text[:230]}")
            s.n[str(k)]=len(L)
def do(w,who,f,tag):
    try: r=f(); t=T(r[1] if isinstance(r,tuple) else r,230)
    except Exception as e: t='REFUSED '+type(e).__name__+' '+str(e)[:230]
    print('  >>',tag,'->',t); return t
def watch(w,mins,lg,every=60):
    last=None; t=0; bad=set()
    for i in range(mins):
        w.run(every); lg.new(); s=where(w)
        if s!=last: print('   ',(i+1),'min',s); last=s
        t+=1
        if i>3 and not any(h.dealings.boat.away for h in H(w).values()) and not any('waterman'==j.kind for h in H(w).values() for j in h.dealings.jobs): break
