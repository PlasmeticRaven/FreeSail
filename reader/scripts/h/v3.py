import os; src=open(os.environ['S']+'/h/v.py').read(); exec(src[:src.index("DOOR=[")])
def bed(mk,tag):
    print('######',tag); w,l,h=mk(); w.run(3600*5); wh(w); pope=l.people.captain; me=caps(w)['Amazon']
    f=lambda: print('    Pope',pope.where,getattr(pope.needs,'asleep',None),'ate',getattr(pope.needs,'ate',None),'| Bowen',me.where,getattr(me.needs,'asleep',None),'ate',getattr(me.needs,'ate',None))
    f()
    for x in('eat','drink','how am i','sleep','where am i','sleep'): P(w,x); f()
    w.run(1200); f(); wh(w); P(w,'where am i','come on deck'); f()
def later():
    w,l=start(); a=w.first_hull; P(w,'standing order "w": every glass then heave the log','send the boat to the frigate with the captain'); w.run(1500); wh(w); n=len(l.log); m=len(a.log); w.run(3700)
    print('Lynx',[e.text[:90] for e in list(l.log)[n:] if 'tanding order' in e.text][:5]); print('Amazon',[e.text[:90] for e in list(a.log)[m:] if 'tanding order' in e.text][:5])
def boatstep():
    "typed at the last moment before the boat goes, or in the boat"
    w,l=start(); a=w.first_hull; P(w,'send the boat to the frigate with the captain')
    for i in range(30):
        w.run(60); me=caps(w)['Amazon']
        if i in(1,5): P(w,'weigh','standing order "b": every glass then weigh','post the book "n"','where am i')
        if me.hull and nm(w,me.hull)=='Lynx': break
    wh(w); P(w,'where am i'); print('rules L',[r.name for r in l.standing.book.rules],'A',[r.name for r in a.standing.book.rules])
def sig():
    w=port(('Lynx','Swift')); a=w.first_hull; print(T(w.world_order('ship "Swift": under the orders of the Lynx'),100)); w.submit('send the boat to the Lynx with the captain'); w.run(1800); wh(w); s=by(w)['Swift']; l=by(w)['Lynx']
    for x in('make the signal to weigh','make the telegraphic signal: send my boat'):
        n=len(s.log); m=len(a.log); P(w,x); w.run(1200)
        for nme,q,k in(('Swift',s,n),('Amazon',a,m)): print('  ',nme,[e.text[:120] for e in list(q.log)[k:] if ('ignal' in e.text or 'eigh' in e.text)])
    n=len(s.log); m=len(a.log); print('  her own captain, a general signal:',T(l.submit('make the signal to weigh',actor='the captain'),200)); w.run(1200)
    for nme,q,k in(('Swift',s,n),('Amazon',a,m)): print('  ',nme,[e.text[:120] for e in list(q.log)[k:] if ('ignal' in e.text or 'eigh' in e.text)])
def book():
    w,l=start(); a=w.first_hull; P(w,'go ashore'); lg=Log(w); watch(w,90,lg); P(w,'weigh','standing order "w": every glass then weigh'); w.run(4000); print('Amazon port',a.dealings.in_port(),'position',a.position); P(w,'where am i','come aboard','hire a waterman','belay the standing order "w"','standing order "x": every glass then come to an anchor'); lg.new(()); wh(w)
def bookvis():
    w,l=start(); w.submit('send the boat to the Lynx with the captain'); w.run(1800); P(w,'go below to the surgeon')
if which=='bed1': bed(aboard,'aboard as a visitor')
if which=='bed2': bed(ashore,'on the quay, a visitor')
if which=='bed3': bed(lambda:(lambda w,l:(P(w,'go ashore'),w.run(3600*1),(w,l,None))[2])(*start()),'on the quay from his own ship')
SC=dict(later=later,boatstep=boatstep,sig=sig,book=book)
if which in SC:
    try: SC[which]()
    except Exception: traceback.print_exc(limit=5)
