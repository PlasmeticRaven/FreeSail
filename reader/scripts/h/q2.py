import os; src=open(os.environ['S']+'/h/q.py').read(); exec(src[:src.index("if __name__=='__main__'")])
def logs(w,n=6):
    for h in H(w).values(): print('   log of',h.ship.name,[e.kind+': '+e.text[:90] for e in list(h.log)[-n:]])
def b1():
    "home by own boat, prompt stuck: is there any way back; and does a save cure it"
    w,l,lg=to_quay(); lsail(w,l); P(w,'come aboard'); watch(w,120,lg); wh(w); print('player hull (players):',w.players.ship.name)
    P(w,'where am i','set the royals','go below','come on deck','beat to quarters','go to the boat','send the boat to the Amazon with the captain','hail the Amazon','come aboard','who has the deck'); w.run(300); logs(w); wh(w)
    from freesail.world import knowledge; print('players person',knowledge.players_person(w).name)
    for road in('checkpoint','replay'):
        x,how=reload(w,road); wh(x); P(x,'where am i')
def b2():
    "the visitor's standing orders etc., aboard and ashore"
    w,l=start(); lg=Log(w); w.submit('send the boat to the Lynx with the captain'); watch(w,60,lg); wh(w)
    X=('standing order "x": every glass then set the royals','heave the log','make her out','ask the lookout what he sees','buy provisions','say good day, sir','muster','strike out "x"','night orders: call me at the change of the wind','load the book "the watch"','send the boat ashore for the prices')
    print('  ABOARD as a visitor'); P(w,*X); P(w,'go ashore'); 
    for _ in range(90):
        w.run(60)
        if caps(w)[w.ship.name].where=='shore' and not l.dealings.boat.away: break
    wh(w); print('  ON THE QUAY'); P(w,*X[:9]); print(' a:', [e.text[:200] for e in list(l.log)[-3:]]); 
    P(w,'standing order "y": every glass then set the royals'); n=len(l.log); w.run(3700); print('  Lynx log since:',[e.kind+': '+e.text[:130] for e in list(l.log)[n:] if 'royal' in e.text or 'Standing' in e.text or 'captain' in e.text.lower()][:10])
def b2h():
    "the same from the quay, ashore from his OWN ship"
    w,l=start(); lg=Log(w); P(w,'go ashore'); watch(w,90,lg); wh(w); P(w,'standing order "y": every glass then set the royals','heave the log','say good day, sir','buy provisions','hire a waterman'); 
def b3():
    "model: officer, captain; the host sails; own ship's boat"
    from freesail.agents.harness import harnesses_of
    w,l=start(); h=model(l,OFF); p=l.stations.holder(h.station.name); M.put_aboard(w,p,w.own,'quarterdeck'); lg=Log(w); w.run(60)
    say(w,p,'where am i'); say(w,p,'go ashore'); say(w,p,'where am i'); w.run(600); say(w,p,'where am i'); say(w,p,'come aboard'); watch(w,120,lg); say(w,p,'where am i'); say(w,p,'set the royals')
    amz=w; print('  Amazon sails',T(w.submit('weigh')),T(w.submit('make sail')))
    for i in range(24):
        w.run(600)
        if w.dealings.in_port() is None: break
    print('  Amazon in port',w.dealings.in_port(),'Lynx',l.dealings.in_port().id)
    for x in('where am i','hire a waterman','come aboard'): say(w,p,x)
    lg.new(()); watch(w,120,lg); print('   ',p.name,nm(w,p.hull) if p.hull else 'NO SHIP',p.where,st(w,p)); 
    for x in('where am i','come aboard','go ashore','make a note: all well'): say(w,p,x)
    print('  Lynx officer: set the royals',T(tools.call(l,'officer of the watch','submit_order',{'text':'set the royals'}),200)); w.run(600); print('   agents',{n:list((x.agents or {}).keys()) for n,x in by(w).items()})
def b4():
    "model by a waterman; and both captains; model captain"
    w,l=start(); h=model(l,OFF); p=l.stations.holder(h.station.name); M.put_aboard(w,p,w.own,'quarterdeck'); lg=Log(w); w.run(60); lg.new(())
    say(w,p,'hire a waterman'); say(w,p,'where am i'); watch(w,90,lg); say(w,p,'where am i'); say(w,p,'hire a waterman'); say(w,p,'where am i'); watch(w,90,lg); say(w,p,'where am i'); say(w,p,'come aboard'); w.run(120); say(w,p,'where am i'); say(w,p,'come aboard'); watch(w,60,lg); say(w,p,'where am i'); say(w,p,'set the royals'); print('   ',st(w,p))
def b5():
    w,l=start(); h=model(l); p=l.people.captain; M.put_aboard(w,p,w.own,'quarterdeck'); w.run(60); lg=Log(w)
    for x in('go ashore','where am i'): say(w,p,x)
def b6():
    "the first boat at the page's road"
    w,l=start(); lg=Log(w)
    P(w,'send the boat to the Lynx with the captain','strangers','what ship is that','send the boat to the frigate with the captain','send the boat to the ship on the starboard bow with the captain','send the boat to her with the captain','send the boat to the stranger with the captain','go to the Lynx','visit the Lynx','go aboard the Lynx','go aboard the frigate','hail the frigate','hail her'); w.run(180); lg.new(('hail','signal','order.rej')); wh(w)
    P(w,'send the boat to the Lynx with the captain'); w.run(120); lg.new(); wh(w)
SC=dict(b1=b1,b2=b2,b2h=b2h,b3=b3,b4=b4,b5=b5,b6=b6)
if which in SC:
    try: SC[which]()
    except Exception: traceback.print_exc(limit=5)
