import os; Q2=open(os.environ['S']+'/h/q2.py').read()
if not os.path.exists('tests/test_visitor_ashore.py'): 
    s0=open(os.environ['S']+'/h/q.py').read().replace('from tests.test_visitor_ashore import at_falmouth','from freesail.world import crews as K\ndef at_falmouth():\n    w=port(("Lynx",)); return w,by(w)["Lynx"]')
    exec(s0[:s0.index("if __name__=='__main__'")]); exec(Q2[Q2.index("def logs("):Q2.index("SC=dict(b1=b1")])
else: exec(Q2[:Q2.index("SC=dict(b1=b1")])
def d1():
    w=port(('Lynx','Swift')); lg=Log(w)
    def go(x):
        k,t=P(w,x); b=w.dealings.boat
        if b.away:
            print('      -> boat to',nm(w,b.to_hull)); 
            for _ in range(60):
                w.run(60)
                if not w.dealings.boat.away: break
            P(w,'where am i','come aboard')
            for _ in range(60):
                w.run(60)
                if not by(w)[nm(w,b.to_hull)].dealings.boat.away if nm(w,b.to_hull) in by(w) else True: break
            for _ in range(20):
                w.run(60)
                if caps(w)['Amazon'].aboard: break
            wh(w)
    P(w,'strangers')
    for x in('send the boat to the frigate on the starboard quarter with the captain','send the boat to the frigate abeam to larboard with the captain','send the boat to the nearest frigate with the captain','send the boat to the frigate bearing NNW with the captain','send the boat to the other frigate with the captain','send the boat to the frigate with the captain'): go(x)
def d2():
    w=port(('Lynx','Swift')); lg=Log(w); P(w,'hail the frigate'); w.run(180); lg.new(('hail',)); P(w,'send the boat to the Lynx with the captain'); 
    if not w.dealings.boat.away: P(w,'hail the frigate on the starboard quarter','hail the frigate abeam to larboard'); w.run(240); lg.new(('hail',)); P(w,'strangers','send the boat to the Lynx with the captain','send the boat to the Swift with the captain')
    print('to',nm(w,w.dealings.boat.to_hull) if w.dealings.boat.away else None)
def d3():
    "older: a visitor's standing order"
    w,l=start(); w.submit('send the boat to the Lynx with the captain'); w.run(1800); wh(w); n=len(l.log); P(w,'where am i','standing order "x": every glass then weigh'); w.run(3000); print([e.text[:80] for e in list(l.log)[n:] if 'weigh' in e.text or 'aweigh' in e.text])
SC=dict(d1=d1,d2=d2,d3=d3)
if which in SC:
    try: SC[which]()
    except Exception: traceback.print_exc(limit=5)
