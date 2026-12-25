import os; src=open(os.environ['S']+'/h/t.py').read(); exec(src[:src.index("SC=dict(may=may")])
def book():
    w,l,h=aboard(); wh(w)
    tail(w,l,lambda:P(w,'draft a book "to sea": standing order "w": every glass then weigh')); wh(w); print('   Pope',l.people.captain.where,l.people.captain.task)
    tail(w,l,lambda:P(w,'the library','the books','read the book "to sea"','library "to sea"')); w.run(600); wh(w)
    print('  her officer (a model):'); 
    def S1(x): print('   >>',x,'->',T(tools.call(l,h.station.name,'submit_order',{'text':x}),300))
    S1('load the book "to sea"'); print('   library',T(tools.call(l,h.station.name,'library',{'topic':'to sea'}),600)); print('   contents',[x for x in T(tools.call(l,h.station.name,'library',{'topic':'contents'}),6000).split('. ') if 'sea' in x][:4])
    print('  her own captain at her prompt (a test\'s hand):'); 
    P(w,'go ashore'); 
    for _ in range(90):
        w.run(60)
        if caps(w)[w.ship.name].where=='shore': break
    tail(w,l,lambda:P(w,'draft a book "two": standing order "v": every glass then weigh')); wh(w)
def bookload():
    "a rules captain or an officer with leave loads it"
    w,l,h=aboard(); P(w,'draft a book "to sea": standing order "w": every glass then weigh'); P(w,'come aboard'); w.run(2400); wh(w)
    w.follow('Lynx') if False else None
    e=l.submit('load the book "to sea"',actor='captain'); print(T(e,300)); print([r.name for r in l.standing.book.rules])
def ask():
    w,l,h=aboard(); n=len(h.turns); P(w,'ask the officer of the watch how she sails','tell the officer of the watch to set the royals'); w.run(120)
    for t in h.turns[n:]:
        c=t.content
        if isinstance(c,dict): print('  SAMPLE',{k:v for k,v in c.items() if k in('question','questions','asked','told','words','you','orders','notices')})
def signal():
    w,l,h=aboard(); print('  her flags',[str(x)[:80] for x in [getattr(l,'signals',None)]]); w.run(200)
    tail(w,l,lambda:P(w,'haul down the signal'))
    tail(w,l,lambda:P(w,'make the signal: proceed to Plymouth')); tail(w,l,lambda:w.run(400)); tail(w,l,lambda:P(w,'make the signal to the Amazon: send a boat','make the private signal','make the signal to weigh')); tail(w,l,lambda:w.run(300))
def files():
    w,l,h=aboard(); 
    tail(w,l,lambda:P(w,'read the standing orders from data/scenarios/merchant-passage.orders')); print('   rules',[r.name for r in l.standing.book.rules][:20])
def modelvis():
    w,l=start(); h=model(l,OFF); p=l.stations.holder(h.station.name); M.put_aboard(w,p,w.own,'quarterdeck'); w.run(60)
    for x in('draft a book "m": standing order "w": every glass then weigh','standing order "w": every glass then weigh','you may tack ship','I have the deck','make the signal: proceed to Plymouth','haul down the signal','hail the Lynx','tell the captain good day','hoist the colours','stand down the officer','write a letter to Mr Harvey: x','captain: carry on','go below','come on deck'): say(w,p,x)
SC=dict(book=book,bookload=bookload,ask=ask,signal=signal,files=files,modelvis=modelvis)
if which in SC:
    try: SC[which]()
    except Exception: traceback.print_exc(limit=5)
