import os; src=open(os.environ['S']+'/h/p4.py').read(); exec(src[:src.index("def cap():")])
from freesail.ui.server import Driver
from tests.test_visitor_ashore import at_falmouth
def typed(w,x):
    d=Driver(w); d.hold(); d.emit_snapshot=lambda *a,**k:None
    try: e=d.submit(x)
    except Exception as ex: return 'EXC',type(ex).__name__+' '+str(ex)
    return getattr(e,'kind','?'),getattr(e,'text',str(e))
def P(w,*xs):
    out=[]
    for x in xs:
        k,t=typed(w,x); print(f'  > {x}\n      {k}: '+' '.join(t.split())[:330]); out.append((k,t))
    return out[-1]
def start(models=False):
    w,l=at_falmouth(); w.people.captain; l.people.captain; return w,l
def wh(w): print('    WHERE',where(w),'| prompt follows',nm(w,w.followed))
def to_quay(first=None,quiet=True):
    w,l=start(); lg=Log(w)
    w.submit('send the boat to the Lynx with the captain'); 
    for _ in range(60):
        w.run(60)
        if not w.dealings.boat.away: break
    P(w,'go ashore')
    for _ in range(120):
        w.run(60)
        if caps(w)[w.ship.name].where=='shore' and not l.dealings.boat.away: break
    lg.new(()); wh(w); return w,l,lg
def lsail(w,l):
    print('   -- the Lynx sails:',[T(l.submit(x,actor='the captain'),70) for x in('weigh','make sail')])
    for i in range(24):
        w.run(600)
        if l.dealings.in_port() is None: break
    print('   -- Lynx in port:',l.dealings.in_port())
def osail(w):
    a=by(w)[[n for n in by(w) if n!='Lynx'][0]]
    print('   -- the own ship sails:',[T(a.submit(x,actor=OFFICER),70) for x in('weigh','make sail')])
    for i in range(24):
        w.run(600)
        if a.dealings.in_port() is None: break
    print('   -- own ship in port:',a.dealings.in_port())
ASH=('where am i','who has the deck','come on deck','ask the lookout','set the royals','weigh','what ship is that','say good day, sir','places','go to the counting house','send the boat to the frigate with the boatswain','send the boat ashore','send for the master','hail the frigate','make the signal: proceed to Plymouth','write in the log: all well','heave the log','take a sight','beat to quarters','give the letter to Mr Harvey','what do i keep','read the log','standing order "x": every hour then set the royals','belay that','hand over the deck','you have the deck','call me at eight bells','make her out','buy 1 ton of tin','buy provisions','the prices','muster','how is her head','follow "Amazon"')
def a1():
    w,l,lg=to_quay(); P(w,*ASH); w.run(120); lg.new(('order.rej','sail','anchor','evolution','person')); wh(w)
    P(w,'come aboard','where am i'); watch(w,120,lg); wh(w); P(w,'where am i','go to the cabin','set the royals','come aboard'); watch(w,60,lg); wh(w); P(w,'where am i','set the royals')
def a2():
    w,l,lg=to_quay(); lsail(w,l); lg.new(('person','order.rej')); wh(w)
    P(w,'where am i','weigh','hire a waterman','come aboard','where am i'); watch(w,120,lg); wh(w); P(w,'where am i','set the royals','come aboard','go ashore')
    watch(w,120,lg); wh(w); P(w,'where am i','hire a waterman'); watch(w,120,lg); wh(w); P(w,'where am i')
def a3():
    w,l,lg=to_quay(); print('purses',{n:getattr(h.purse,'pounds',None) for n,h in by(w).items()}); P(w,'hire a waterman','where am i'); w.run(600); P(w,'where am i','set the royals','come aboard','hire a waterman'); watch(w,120,lg); wh(w); print('purses',{n:getattr(h.purse,'pounds',None) for n,h in by(w).items()}); P(w,'where am i','set the royals')
def a4():
    w,l,lg=to_quay(); osail(w); lsail(w,l); wh(w); P(w,'where am i','come aboard','hire a waterman','weigh','places','go to the counting house','where am i','come on deck','write a letter to the Amazon: come for me'); w.run(600); lg.new(); wh(w)
def a5():
    w,l,lg=to_quay(); osail(w); wh(w); P(w,'where am i','come aboard'); watch(w,120,lg); wh(w); P(w,'where am i','come aboard')
def a6():
    "her boat away when he asks; then each boat"
    w,l,lg=to_quay(); print(T(l.submit('send the boat ashore for the prices',actor=OFFICER))); w.run(120); P(w,'come aboard','where am i','hire a waterman'); watch(w,150,lg); P(w,'come aboard'); w.run(900); P(w,'where am i','belay that','go ashore','set the royals','go to the cabin'); watch(w,120,lg); wh(w)
SC=dict(a1=a1,a2=a2,a3=a3,a4=a4,a5=a5,a6=a6)
if __name__=='__main__' and which in SC:
    try: SC[which]()
    except Exception: traceback.print_exc(limit=5)
