from lib import *
G=[(0,12),(30,20),(60,30),(120,40),(240,50),(600,50)]
def till(w,state,mx=400):
    for _ in range(mx):
        if sea(w)[0]==state: return
        w.run(60)
m=sys.argv[1]
if m=='refuse':
    w,h=make(G); till(w,'heavy'); print('##',sea(w)); q(w,'go to the jolly boat','come aboard'); w.run(200)
    o=w.people.find('the surgeon').name
    till(w,'very heavy'); print('##',sea(w),w.clock.tick)
    q(w,'go to the boat','go to the cutter','man the launch','hoist out the launch',f'send the boat to the Harpy with {o}','send the boat to the Harpy','send the boat ashore','send the boat ashore for water','tow her with the boat','a man overboard','lower a boat','veer the launch astern','where is the boat','the boat','the boats')
    with w.as_hull(h): e=h.submit('send the boat to the frigate'); print('   Harpy >',e.text[:200])
if m=='errand':
    w,h=make(G,off_nm=1.5); o=w.people.find('the surgeon').name; n0=len(w.people.people)
    for _ in range(400):
        if w.clock.tick>=255*60+0: break
        w.run(60)
    print('##',sea(w),w.clock.tick,'off',round(bearing_and_distance(w.position,h.position)[1]/1852,2)); q(w,f'send the boat to the Harpy with {o}'); b=w.dealings.boat; t=w.clock.tick
    for k in range(90):
        w.run(60)
        if k%8==0 or not b.away: print('     ',w.clock.tick,sea(w)[0],'away',b.away,'stage',getattr(b,'stage',None),'hull',b.hull,'lost',b.lost,'|',o,w.people.find(o).hull if w.people.find(o) else None,w.people.find(o).where if w.people.find(o) else None)
        if not b.away: break
    show(w,t)
    q(w,f'where is {o}','the boat')
if m in('near','far','stay'):
    w,h=make(G); q(w,'go to the boat') ; ship=w.players if hasattr(w,'players') else None; B0=w.own
    from freesail.world import knowledge
    q(w,'come aboard'); w.run(300)
    while w.clock.tick<250*60: w.run(60)
    t=w.clock.tick; q(w,'go to the boat'); first=w.__dict__['_own']
    if m!='near': q(w,'out oars','give way','steer SW'); w.run(600); q(w,'hold water')
    last=None
    for k in range(60):
        w.run(60)
        if sea(w)[0]=='very heavy': break
    boat=w.own; d=bearing_and_distance(boat.position,first.position)[1]/185.2; print('  caught at',w.clock.tick,'cables from her',round(d,1),'ship speed'); show(boat,t,('sea','swamp')); print('   ship:'); show(first,t,('sea','swamp'))
    t2=w.clock.tick
    if m!='stay': q(w,'come alongside')
    for k in range(40):
        w.run(60); me=knowledge.players_person(w)
        if w.own is not boat and w.own is first: print('   aboard at',(w.clock.tick-t2)//60,'min; dead',first.people.captain.dead); break
        if k<14 and m!='near': print('      min',k+1,'cables',round(bearing_and_distance(boat.position,first.position)[1]/185.2,1),'speed')
    show(first,t2); print('  own log of the boat:'); show(boat,t2)
    q(w,'the people','where am I','muster','the boat','set the topsails','who has the deck','the captain',n=420)
    c=first.people.captain; print('   captain:',c.name,c.dead,c.where,c.hull); print('   station captain:',getattr(first.stations.holder('captain'),'name',None))
    w.run(1200); show(first,t2+700); q(w,'heave the log','go below')
