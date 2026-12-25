import os; src=open(os.environ['S']+'/h/v.py').read(); exec(src[:src.index("DOOR=[")])
def ashore_nobody():
    w,l,h=ashore(); rich(w,l); return w,l,h
def purse():
    w,l,h=ashore(); rich(w,l); print(pur(w)); tail(w,l,lambda:P(w,'hire a waterman')); print('PURSES after the visitor hires a waterman',pur(w)); w.run(3000); wh(w)
    for x in('go ashore',): P(w,x)
    for _ in range(90):
        w.run(60)
        if caps(w)['Amazon'].where=='shore': break
    P(w,'go to the market','buy 1 ton of coal','sell 1 ton of coal','go to the tavern','go to the yard','the places ashore','lay in provisions for ten days','take in water','buy a chart','buy a sextant','engage a pilot','enter two men','send the coal aboard','go to the post','post a letter to Mr Hale: well','write a letter to Mr Hale: well','post the letter','pay the postage','hire a boat','buy a letter','bribe the clerk','give a guinea to the waterman','go to the counting house','take a freight for London','sell the cargo','insure the ship','go to the port admiral','ask for orders','go to the hospital','eat','drink','sleep'); print('PURSES',pur(w)); wh(w)
def own():
    "her own captain on the quay beside his own ship"
    w,l=start(); P(w,'go ashore'); lg=Log(w); watch(w,90,lg); wh(w)
    X=['where am i','weigh','set the royals','heave the lead','heave the log','make her out','short allowance','beat to quarters','standing order "w": every glass then weigh','standing orders','belay the standing order "w"','draft a book "n": standing order "z": every glass then weigh','post the book "n"','tell the officer of the watch to weigh','ask the lookout what he sees','hail the ship','say good day','send for the master','send the boat ashore','send the boat for me','make the signal to weigh','call all hands','captain: carry on','I have the deck','you may tack ship','hoist the colours','write a letter to the first lieutenant: send the boat','buy 1 ton of coal','take a pilot','enter two men','muster','the strangers','hire a boat']
    P(w,*X); print('rules',[r.name for r in w.standing.book.rules] if hasattr(w,'standing') else None); w.run(3700); print('AT ANCHOR',w.at_anchor,wh(w)); print([e.text[:100] for e in list(w.log)[-200:] if 'weigh' in e.text][:5])
    P(w,'come aboard'); lg.new(()); watch(w,120,lg); wh(w)
def stranded():
    "his own captain ashore: the ship's boat lost, no purse; ship sails under a standing order"
    w,l=start(); P(w,'go ashore'); lg=Log(w); watch(w,90,lg)
    w.dealings.boat.lost='stove'; w.purse.pounds=0.0; P(w,'come aboard','hire a waterman','send the boat ashore','write a letter to Captain Pope: send your boat','make the signal to the Lynx','hail the Lynx'); w.purse.pounds=1.0; P(w,'hire a waterman'); watch(w,90,lg); wh(w)
def later():
    "orders given before the visit, taking effect while he is aboard her; and a station's leave"
    w,l=start(); h=off(l); P(w,'standing order "w": every glass then heave the log','make the signal to weigh','send the boat to the frigate with the captain'); w.run(1500); wh(w); n=len(l.log); m=len(w.own.log); w.run(3700)
    print('Lynx',[e.text[:90] for e in list(l.log)[n:] if 'tanding' in e.text][:5]); print('Amazon',[e.text[:90] for e in list(w.own.log)[m:] if 'tanding' in e.text or 'ignal' in e.text][:5]); wh(w)
def sig():
    "his signal to his own ship: who obeys"
    w=port(('Lynx','Swift')); print(T(w.world_order('ship "Swift": under the orders of the Lynx'),100)); w.submit('send the boat to the Lynx with the captain'); w.run(1800); wh(w); s=by(w)['Swift']; a=w.own
    for x in('make the signal to weigh','make the signal to anchor','make the telegraphic signal: send my boat'):
        n=len(s.log); m=len(a.log); P(w,x); w.run(900); print('  Swift',[e.kind+': '+e.text[:110] for e in list(s.log)[n:] if 'ignal' in e.text or 'eigh' in e.text]); print('  Amazon',[e.kind+': '+e.text[:140] for e in list(a.log)[m:] if 'ignal' in e.text or 'eigh' in e.text])
    P(w,'make the signal to weigh and the Swift to weigh','make the signal for the Swift to weigh','make the signal: the Swift to chase',"make the Swift's signal to weigh",'haul down the signal')
SC=dict(purse=purse,own=own,stranded=stranded,later=later,sig=sig)
if which in SC:
    try: SC[which]()
    except Exception: traceback.print_exc(limit=5)
