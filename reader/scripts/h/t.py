import os; src=open(os.environ['S']+'/h/q2.py').read(); exec(src[:src.index("SC=dict(b1=b1")])
def off(h_):
    h=model(h_,OFF); return h
def aboard(n='Lynx',officer=True):
    w,l=start(); h=off(l) if officer else None; w.submit('send the boat to the Lynx with the captain')
    for _ in range(60):
        w.run(60)
        if not w.dealings.boat.away: break
    return w,l,h
def ashore():
    w,l,h=aboard(); P(w,'go ashore')
    for _ in range(120):
        w.run(60)
        if caps(w)[w.ship.name].where=='shore' and not l.dealings.boat.away: break
    return w,l,h
def tail(w,l,f):
    n={k:len(h.log) for k,h in by(w).items()}; f()
    for k,h in by(w).items():
        for e in list(h.log)[n[k]:]:
            if e.kind!='order.rejected': print(f'        [{k}] {e.kind} by {e.actor}: {e.text[:210]}')
MAY=['say good day, Captain Pope','say to the officer of the watch: a fine morning','ask the officer of the watch how she sails','tell the officer of the watch I should set the royals','tell the officer of the watch to set the royals','tell the captain I am obliged','ask Captain Pope how he does','hail the Amazon','hail the frigate','hail the Amazon: send my boat','make the signal: proceed to Plymouth','answer the signal','repeat the signal','haul down the signal','make the signal to chase','make the signal enemy in sight bearing SW','make the telegraphic signal: send my boat','write a letter to Mr Harvey: come at noon','read the letter','give the letter to the officer of the watch','eat','drink','how am i','go below','come on deck','go to the gunroom','come on deck','go aloft','come on deck','where am i','the strangers','the log','ask the lookout what he sees','the master','sleep','come on deck','go to the boat']
NOT=['I have the deck','you have the deck','take the deck','Mr Newton, you have the deck','stand down the officer','resume the officer','you may tack ship','you may not set the royals','take back your leave','officer, you may set the royals','standing order "w": every glass then weigh','belay the standing order "w"','belay "w"','belay all standing orders','standing orders','captain: carry on','carry on','captain: intent bound for Brest','hoist the colours','haul down the colours','hoist false colours','dress ship','undress ship','show the private signal','strike the colours','show a light','night orders: call me at eight bells','draft a book "x": every glass then set the royals','load the book "on passage"','unload the book "on passage"','amend the standing order "w": every hour then weigh','read the standing orders from x.txt','call all hands','beat to quarters','pipe to dinner','set the watch','short allowance','send for the master','call the officer','promote Mr Newton','take command of the Lynx','transfer ten men to the Amazon','surrender','cease firing','engage her','open the letter','muster','make her out','heave the log','take a sight','survey the harbour','wear ship','take the pilot','send the boat ashore','belay that','as you were','Mr Newton: set the royals','officer of the watch: set the royals','tell the hands to make sail','order the officer to weigh','let the officer weigh']
def L(lines,mk):
    w,l,h=mk(); wh(w)
    for x in lines: tail(w,l,lambda:P(w,x)); w.run(5)
    w.run(300); wh(w); print('book rules',[r.name for r in l.standing.book.rules][:12],'officer',st(w,l.stations.holder(h.station.name)),'has deck',h.agent.has_deck,'anchor',l.at_anchor)
def may(): L(MAY,aboard)
def nots(): L(NOT,aboard)
def quay(): L(NOT+MAY[:17],ashore)
def must1():
    w,l,lg=to_quay(); lsail(w,l); P(w,'come aboard'); watch(w,120,lg); wh(w); P(w,'where am i','set the royals','heave the log','go below','come on deck','beat to quarters'); tail(w,l,lambda:w.run(300)); 
    for road in('checkpoint','replay'): x,how=reload(w,road); print(how); wh(x); P(x,'where am i','set the courses')
def oneship():
    w,l,lg=to_quay(); print(T(l.submit('send the boat ashore for the prices',actor=OFFICER))); w.run(400); P(w,'come aboard'); watch(w,150,lg); wh(w); P(w,'where am i','set the royals')
def oneship2():
    "both boats away"
    w,l,lg=to_quay(); amz=by(w)[w.ship.name]
    print(T(l.submit('send the boat ashore for the prices',actor=OFFICER)),T(amz.submit('send the boat ashore for the prices',actor=OFFICER))); w.run(400); P(w,'come aboard','hire a waterman')
def deckcap():
    "host captain's own orders unaffected, and the home ship's captain at home"
    w,l,h=aboard(); print(T(l.submit('standing order "h": every glass then heave the log'))); print(T(l.submit('hoist the colours'))); P(w,'come aboard'); w.run(1800); wh(w); P(w,'standing order "a": every glass then heave the log','hoist the colours','I have the deck','you may tack ship'); 
SC=dict(may=may,nots=nots,quay=quay,must1=must1,oneship=oneship,oneship2=oneship2,deckcap=deckcap)
if which in SC:
    try: SC[which]()
    except Exception: traceback.print_exc(limit=5)
