import sys; M0=sys.argv[1]; sys.argv=['x','none']
exec(open(__import__('os').environ['S']+'/bt/sunk.py').read()); M=M0
from freesail.world import boats as BT
def lst(f): print('     boats:',[(getattr(s,'name',s)) for s in (getattr(f.ship.spec,'boats',None) or getattr(getattr(f.ship.spec,'crew',None),'boats',None) or [])], '| out:',[(x.id,getattr(getattr(x.ship,'spec',None),'name','')) for x in w.hulls.values() if getattr(x,'boat_of',None)])
if M=='tow':
    exec(open(os.environ['S']+'/of/lib.py').read().split("def log(")[0].split("import sys,os,math,re,random,json,time; sys.path.insert(0,os.getcwd())")[1])
    for o in ('tow her with the boat','tow her with the launch','tow her with the jolly boat','tow her with the cutter','tow her with the pinnace','tow her with the boat to the E','tow her with the barge'):
        w=mk('frigate-36',(50.152,-5.045),13,1.0,90); w.run(5)
        if 'ground' not in w.__dict__ and not w.ground.aground: print('afloat')
        q(w,o,n=260); t=(w.ship.extra.get('tow') or {}); w.run(1500); print('     pull',round(float((w.ship.extra.get('tow') or t or {}).get('force_n',0) or 0)),'aground',w.ground.aground); w.submit('recall the boat')
if M=='named':
    w,h=make([(0,2)],off_nm=.3); w.run(600); f=w.own; lst(f); o=f.people.find('the surgeon').name
    for b in ('the jolly boat','the cutter','the launch','the boat'):
        t=w.clock.tick; q(w,f'send {b} to the Harpy with {o}',n=200); w.run(60); st(w); w.run(3000); q(w,f'send {b} to fetch {o} from the Harpy',n=150); w.run(3000); show(f,t,('away for','hoisted'),150)
    sink(h); w.run(120)
    for b in ('the jolly boat','the launch','the boat'): q(w,f'send {b} to the Harpy with {o}',n=230)
if M=='under':
    for b in ('the jolly boat','the launch'):
        w,h=make([(0,2)],off_nm=.4); w.run(600); f=w.own; o=f.people.find('the surgeon').name; q(w,f'send {b} to the Harpy with {o}',n=180); w.run(200); sink(h); t=w.clock.tick; w.run(3600); show(f,t,pat,230); print('   ',o,f.people.find(o).hull,f.people.find(o).where); st(w)
if M=='hands':
    for who in ('ours','hers'):
        w,h=make([(0,2)],off_nm=.4); w.run(600); f=w.own; o=f.people.find('the surgeon').name; n0=len(h.ship.extra['crew'].sailors); q(w,'hail her: what ship is that?',n=150); q(w,f'transfer {o} and eight hands to the Harpy',n=250); w.run(300); sink(f if who=='ours' else h); t=w.clock.tick; w.run(4200); print('## sinks:',who,'| Harpy muster',n0,len(h.ship.extra['crew'].sailors),'ours',len(f.ship.extra['crew'].sailors)); show(f,t,pat,260); show(h,t,('aboard','launch','gone down'),260); p=[x for x in w.registry.persons() if x.name==o][0]; print('   ',o,p.hull,p.where,p.aboard)
if M=='quay':
    w=at_anchor_in(CARRICK_ROAD,ship=FRIGATE); f=w.own; q(w,'go to the boat'); w.run(60); b=w.own; q(w,'pull for the quay'); w.run(5400); show(b,0,('quay','beach','land'),200); p0=w.position; sink(f); t=w.clock.tick; w.run(1800); from freesail.world.geo import bearing_and_distance as bd
    print('   held at the quay after she sank, moved m',round(bd(p0,w.position)[1],1),'aground',bool(w.ground.aground) if w.ground else None); q(w,'where am I','come alongside','come aboard','give way','pull for the quay','go ashore'); w.run(900); show(b,t,('boat','quay','gone','ashore'),220); st(w)

if M=='named2':
    for o_ in ('send the launch to the Harpy with {o}','send the barge to the Harpy with {o}','send the pinnace to the Harpy with {o}','send the second cutter to the Harpy with {o}','send the first cutter to the Harpy with {o}','send the boat to the Harpy with {o}'):
        w,h=make([(0,2)],off_nm=.3); w.run(300); f=w.own; o=f.people.find('the surgeon').name; t=w.clock.tick; q(w,o_.format(o=o),n=170); w.run(3); show(f,t,('away for',),150); w.run(200); sink(h); w.run(3000); show(f,t,('no ship where','hoisted in'),150); q(w,o_.format(o=o),n=150)
if M=='goto':
    for b in ('the barge','the jolly boat','the second cutter','the pinnace','the launch','the boat'):
        w,h=make([(0,2)],off_nm=.3); w.run(300); f=w.own; q(w,f'go to {b}',n=170); w.run(30); print('     he is in',w.own.id); t=w.clock.tick; sink(f); w.run(120); q(w,'come alongside','come alongside the Harpy',n=170); w.run(900); st(w,f)
if M=='lent':
    from tests.test_company_moved import cutter_and_the_fly_taken_up
    for who in ('giver','taker'):
        for late in (30,120,600):
            w,cutter,fly,me=cutter_and_the_fly_taken_up(); g=w.own; to=cutter if g.id==fly.id else fly; mate=next(p for p in fly.people.people if p.role=='mate').name
            n0=(len(g.ship.extra['crew'].sailors),len(to.ship.extra['crew'].sailors)); q(w,f'transfer {mate} and two hands to the Sherbourne',n=170); t=w.clock.tick; w.run(late); sink(g if who=='giver' else to); w.run(2400); p=[x for x in w.registry.persons() if x.name==mate][0]
            print('## sinks:',who,late,'s | musters before',n0,'after',(len(g.ship.extra['crew'].sailors),len(to.ship.extra['crew'].sailors)),'|',mate,p.hull,p.where,p.aboard,'dead',getattr(p,'dead',0)); show(g,t,('boat','hands','aboard','gone down','yawl','no ship'),210); show(to,t,('came aboard','hands','aboard from'),210)
