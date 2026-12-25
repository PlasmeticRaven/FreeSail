import os; exec(open(os.environ['S']+'/h/p.py').read())
which=sys.argv[1]
def visit(w,names,to=None,place='quarterdeck'):
    c=caps(w)
    for n in names: M.put_aboard(w,c[n],to or w.own,place)
def S_(name,f):
    if name!=which: return
    print('##',name)
    try: f()
    except Exception: traceback.print_exc(limit=4)
def two():
    w=port(); lg=Log(w); c=caps(w); visit(w,['Lynx','Swift']); w.run(60); lg.new(()); print(where(w))
    do(w,0,lambda:M.go_ashore(w,c['Lynx']),"Lynx's go ashore"); do(w,0,lambda:M.go_ashore(w,c['Swift']),"Swift's go ashore, the boat away"); do(w,0,lambda:M.by_waterman(w,c['Swift']),"Swift's by waterman"); watch(w,120,lg)
    do(w,0,lambda:M.by_waterman(w,c['Lynx']),"Lynx's comes off by a waterman"); do(w,0,lambda:M.come_aboard(w,c['Swift']),"Swift's come aboard"); watch(w,120,lg)
    do(w,0,lambda:M.come_aboard(w,c['Swift']),"Swift's come aboard (home)"); watch(w,60,lg); do(w,0,lambda:M.come_aboard(w,c['Lynx']),"Lynx's come aboard (home)"); watch(w,60,lg); print('home',athome(w),'lost',lost(w))
def twowater():
    w=port(); lg=Log(w); c=caps(w); visit(w,['Lynx','Swift']); w.run(60); print(where(w))
    for s in('Lynx','Swift',w.ship.name): do(w,0,lambda:M.by_waterman(w,c[s]),s+"'s by waterman"); w.run(120)
    watch(w,120,lg)
    for s in(w.ship.name,'Swift','Lynx'): do(w,0,lambda:M.by_waterman(w,c[s]),s+"'s off by waterman"); w.run(120)
    watch(w,120,lg); print('lost',lost(w))
def host():
    w=port(); lg=Log(w); c=caps(w); visit(w,['Lynx']); w.run(60); print(where(w)); me=w.ship.name
    do(w,0,lambda:w.submit('go ashore'),"the host's captain go ashore"); watch(w,120,lg)
    do(w,0,lambda:M.go_ashore(w,c['Lynx']),"then the visitor go ashore"); watch(w,120,lg)
    do(w,0,lambda:w.submit('come aboard'),"the host's captain come aboard, the visitor on the quay too"); watch(w,120,lg)
    do(w,0,lambda:M.come_aboard(w,c['Lynx']),"the visitor come aboard"); watch(w,120,lg); print('lost',lost(w))
def refused():
    from freesail.orders.errors import OrderError
    w=port(); lg=Log(w); c=caps(w); visit(w,['Lynx','Swift']); w.submit('go to the cabin'); c['Swift'].where='gunroom'; w.run(60); print(where(w))
    r=w.ship.extra["evolutions"]; own=r.start
    print('  honest try: beat to quarters ->',T(w.submit('beat to quarters'))); w.run(120)
    do(w,0,lambda:M.go_ashore(w,c['Lynx']),"Lynx's go ashore at quarters"); print('   ',where(w),'boat away',w.dealings.boat.away); do(w,0,lambda:M.come_aboard(w,c['Swift']),"Swift's come aboard at quarters"); print('   ',where(w),'boat away',w.dealings.boat.away)
    def busy(*a,**k): raise OrderError('The hands are at quarters.')
    r.start=busy
    for s in('Lynx','Swift'): do(w,0,lambda:M.go_ashore(w,c[s]),s+"'s go ashore, refused"); print('   ',where(w),'boat',w.dealings.boat.away,w.dealings.boat.people)
    do(w,0,lambda:w.submit('go ashore'),"host's go ashore, refused"); print('   ',where(w))
    r.start=own
    w.submit('secure from quarters'); w.run(300)
    do(w,0,lambda:M.by_waterman(w,c['Lynx']),"Lynx's by waterman"); watch(w,90,lg); r.start=busy; do(w,0,lambda:M.come_aboard(w,c['Lynx']),"come aboard refused, on the quay"); print('   ',where(w)); r.start=own; do(w,0,lambda:M.come_aboard(w,c['Lynx']),"come aboard"); watch(w,90,lg); print('lost',lost(w))
def twohulls():
    w=port(); lg=Log(w); c=caps(w); b=by(w); M.put_aboard(w,c['Lynx'],w.own,'quarterdeck'); w.run(60); print(where(w))
    # Swift's own captain by Swift's boat; Lynx's captain, a visitor in the Amazon, by hers, at once
    do(w,0,lambda:M.go_ashore(w,c['Lynx']),"Lynx's (in the Amazon) go ashore"); do(w,0,lambda:M.go_ashore(b['Swift'],c['Swift']),"Swift's own go ashore in her boat"); watch(w,120,lg)
    do(w,0,lambda:M.come_aboard(b['Swift'],c['Swift']),"Swift's come aboard"); do(w,0,lambda:M.come_aboard(w,c['Lynx']),"Lynx's come aboard"); watch(w,120,lg); print('lost',lost(w))
def twohulls2():
    w=port(); lg=Log(w); c=caps(w); b=by(w); me=w.ship.name; M.put_aboard(w,c['Lynx'],b['Swift'],'quarterdeck'); M.put_aboard(w,c['Swift'],w.own,'quarterdeck'); w.run(60); print(where(w))
    do(w,0,lambda:M.go_ashore(b['Swift'],c['Lynx']),"Lynx's (in the Swift) go ashore"); do(w,0,lambda:M.go_ashore(w,c['Swift']),"Swift's (in the Amazon) go ashore"); watch(w,120,lg)
    do(w,0,lambda:M.come_aboard(b['Swift'],c['Lynx']),"Lynx's come aboard"); do(w,0,lambda:M.come_aboard(w,c['Swift']),"Swift's come aboard"); watch(w,120,lg); print('lost',lost(w))
def ownship():
    w=port(); lg=Log(w); c=caps(w); b=by(w); visit(w,['Lynx']); w.run(60); print(where(w))
    do(w,0,lambda:M.go_ashore(w,c['Lynx']),"go ashore"); watch(w,120,lg)
    for x in(f"send the boat ashore for {c['Lynx'].name}","send the boat ashore for the captain","send the boat in for the captain","send the boat ashore to fetch the captain"): 
        t=do(w,0,lambda:b['Lynx'].submit(x,actor=OFFICER),'Lynx: '+x)
        if b['Lynx'].dealings.boat.away: watch(w,120,lg); break
    do(w,0,lambda:M.come_aboard(b['Lynx'],c['Lynx']),"come aboard asked of his own ship"); watch(w,120,lg); print('lost',lost(w))
def sails():
    w=port(); lg=Log(w); c=caps(w); b=by(w); visit(w,['Lynx']); w.run(60)
    do(w,0,lambda:M.go_ashore(w,c['Lynx']),"go ashore"); watch(w,120,lg)
    for x in('weigh','make sail','shape a course for Plymouth'): print('  host:',x,'->',T(w.submit(x)))
    for i in range(16):
        w.run(900); lg.new()
        if w.dealings.in_port() is None: break
    print('   host in port',w.dealings.in_port(),w.position); print('   ',where(w))
    do(w,0,lambda:M.come_aboard(w,c['Lynx']),"come aboard (host gone)"); do(w,0,lambda:M.by_waterman(w,c['Lynx']),"waterman (host gone)")
    do(w,0,lambda:M.come_aboard(b['Lynx'],c['Lynx']),"come aboard, his own ship in the port"); watch(w,120,lg); print('   ',where(w)); do(w,0,lambda:M.by_waterman(b['Lynx'],c['Lynx']),"waterman to his own ship"); watch(w,120,lg); print('lost',lost(w))
for n,f in dict(two=two,twowater=twowater,host=host,refused=refused,twohulls=twohulls,twohulls2=twohulls2,ownship=ownship,sails=sails).items(): S_(n,f)
