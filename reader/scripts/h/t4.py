import os; src=open(os.environ['S']+'/h/t2.py').read(); exec(src[:src.index("SC=dict(book=book")])
def man():
    "a manifest given to her boat"
    w,l,h=aboard(); l.purse.pounds=500; tail(w,l,lambda:P(w,'draft a book "cargo": buy 1 ton of tin','give the book "cargo" to the boat','buy 1 ton of tin','sell 1 ton of tin')); w.run(5400); print('   purse',l.purse.pounds,[e.text[:120] for e in list(l.log) if 'tin' in e.text and e.kind!='order.rejected'][-4:])
def squad():
    "a ship under the Lynx's orders obeys the visitor's signal?"
    w=port(('Lynx','Swift')); l=by(w)['Lynx']; 
    for x in('ship "Swift": under the orders of the Lynx','ship "Swift": under the orders of the ship "Lynx"','ship "Swift": under the orders of "Lynx"'):
        e=w.world_order(x); print(x,'->',T(e,200))
        if e.data.get('result')=='done': break
    w.submit('send the boat to the Lynx with the captain'); w.run(1800); wh(w); n=len(by(w)['Swift'].log)
    P(w,'make the signal to weigh'); w.run(1200); print('  Swift:',[e.kind+': '+e.text[:120] for e in list(by(w)['Swift'].log)[n:] if 'ignal' in e.text or 'weigh' in e.text or 'nchor' in e.text]); print('  Swift in port/anchor',by(w)['Swift'].at_anchor)
def legit():
    "saves while the player is rightly in a boat: each opens with him in it"
    for name,x,run in(('hoisting out','go ashore',60),('pulling in','go ashore',900),('waterman','hire a waterman',600),('to the Lynx','send the boat to the Lynx with the captain',120),('manned boat','go to the boat',900)):
        w,l=start(); P(w,x); w.run(run); me=w.people.captain; print('  ',name,where(w),'| hull',me.hull,'where',me.where)
        for road in('checkpoint','replay'):
            import tempfile; from freesail.core import replay as R
            p=tempfile.mktemp(suffix='.json'); R.save_to_file(w,p,checkpoint=road=='checkpoint'); y,r=R.load_report(p,ship_factory); m2=caps(y)[w.ship.name]; print('     ',road,r.how,'same',(m2.where,str(m2.hull))==(me.where,str(me.hull)),where(y),[z for z in r.words if 'boat' in z])
            P(y,'where am i')
def towed():
    w,l=start(); P(w,'go to the boat'); w.run(1200); wh(w); P(w,'where am i','come aboard'); w.run(300); wh(w)
SC=dict(man=man,squad=squad,legit=legit,towed=towed)
if which in SC:
    try: SC[which]()
    except Exception: traceback.print_exc(limit=5)
