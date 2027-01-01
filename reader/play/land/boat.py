"""The Amazon at anchor in Carrick Road, a merchant brig at anchor off Swanpool, behind Pendennis. The captain goes for her in his launch, and comes back; what the boat and the ship see of each other, and what is refused. boat.py K [brig] [ship] [start]"""
import sys; exec(open(sys.argv[1]+'/scene.py').read())
brig=dict(id='nancy',description='merchant brig',name='Nancy',nation='britain',position=sys.argv[2] if len(sys.argv)>2 else '50 08.35 N 5 04.0 W',lies='at anchor',goal='patrolling off Falmouth within 5 miles',free_intent='lie at an anchor and wait',colours='shown')
w=game(sys.argv[3] if len(sys.argv)>3 else '50 09.1 N 5 02.2 W',ships=[brig],orders=['let go the best bower'],wind=(270,8),start=sys.argv[4] if len(sys.argv)>4 else '1805-06-12T10:00'); w.run(300); v=w.vessels.find('Nancy'); print('the rule',has(w,v),f'{nm(w.position,v.position):.2f} miles',seen(w))
for o in ('send the boat to the Nancy','go to the launch','give way','pull for the Nancy','pull for 50 08.3 N 5 02.3 W'): say(w,o)
last=None; stage=0; n={}
for k in range(150):
    w.run(60); b=w.own
    for h in {id(w.own):w.own,id(w.first_hull):w.first_hull}.values():
        L=list(h.log); 
        for e in L[n.get(h.id,0):]:
            if e.kind.startswith(('lookout.s','lookout.made','lookout.land','boat','oars','person')) : print('   ',w.clock.ship_time.strftime('%H:%M'),h.id,e.kind,'|',e.text[:200])
        n[h.id]=len(L)
    r=has(w,v,b); a=has(w,w.first_hull,b) if b is not w.first_hull and hasattr(w.first_hull,'deck_m') else None
    if (r,stage)!=last: print(f'{w.clock.ship_time:%H:%M} {b.id} at {b.position.lat_deg:.4f} {b.position.lon_deg:.4f}; the Nancy {nm(b.position,v.position):.2f} miles; the boat has of her: {r}; the ship has: {has(w,v,w.first_hull)}; our ship is {nm(b.position,w.first_hull.position):.2f} miles'); last=(r,stage)
    if stage==0 and b.position.lat_deg<50.1392: stage=1; say(w,'pull for the Nancy'); last=None
    if stage==1 and nm(b.position,v.position)<0.1: stage=2; [say(w,o) for o in ('pull for 50 08.3 N 5 02.3 W',)]; last=None
    if stage==2 and b.position.lon_deg>-5.0405: stage=3; say(w,'come alongside'); last=None
    if stage==3 and b is w.first_hull: print('hoisted in'); break
