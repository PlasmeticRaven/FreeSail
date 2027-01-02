import os; exec(open(os.environ['S']+'/b2s/lib.py').read()); m=sys.argv[1]
def sq(under=True,night=False):
    w=sea(FR,when=datetime(1805,6,12,23 if night else 10,0),crewed={'cap':3})
    for n,d,b,o in (('Medea','frigate',90,.5),('Harpy','brig-sloop',120,1.0),('Nancy','merchant brig',60,1.2)): put(w,d,'britain',at(w,b,o),'bound for Falmouth',intent='keep the station off the Lizard within 30 miles',name=n)
    return w
if m=='squad':
    w=sq(); wo(w,'squadron: "the trade" of Britain under the Medea with us, the Harpy, the Nancy, bound for Falmouth'); w.run(900); t=w.clock.tick
    for o in ('make sail','tack','alter the course to starboard','heave to'):
        t=w.clock.tick; wo(w,f'ship "Medea": order make the signal to {o}'); w.run(900); print('##',o); log(w,t,'signal',n=200); [log(v.crew,t,'signal.read|signal.obey|signal.answ|captain.signal',n=160,who=v.name) for v in w.vessels.vessels if v.crew is not None and v.name!='Medea']
if m=='ours':
    w=sq(); wo(w,'squadron: "the squadron" of Britain under us with the Medea, the Harpy, and the Nancy, cruise off the Lizard'); w.run(900)
    for o in ('make the signal to tack','make the signal land ho','make the signal friendly ship','make the signal to fill our water','make the signal xyzzy','make the signal No. 11','make the signal to alter the course to starboard'):
        t=w.clock.tick; q(w,o,n=420); w.run(420); [log(v.crew,t,'signal.read|signal.obey|captain.signal',n=160,who=v.name) for v in w.vessels.vessels if v.crew is not None]
if m=='night':
    w=sq(night=True); far=put(w,'brig-sloop','britain',at(w,90,2.5),'bound for Falmouth',name='Ferret'); wo(w,'squadron: "the squadron" of Britain under us with the Medea, the Harpy, the Ferret, cruise off the Lizard'); w.run(300)
    for o in ('make the signal to alter the course to starboard','make the signal to alter the course to port'):
        t=w.clock.tick; q(w,o); w.run(900); log(w,t,'signal',n=180); print('  Ferret',far.crew is not None,round(far.heading_deg),[str(x)[:60] for x in far.plan[:2]])
if m=='boat':
    w=sea(FR,crewed={'cap':3}); b=put(w,'brig-sloop','britain',at(w,90,.4),'bound for Falmouth',intent='bound for Falmouth',name='Harpy'); w.submit('heave to'); w.run(61); c=b.crew; h=c.captain
    wo(w,'ship "Harpy": order heave to'); w.run(600); wo(w,'ship "Harpy": order send the boat to the Amazon'); 
    print('ships',w.own.name); t=c.clock.tick
    for i in range(12): w.run(600); bt=c.dealings.boat; print('  +%d min'%((i+1)*10),'hove to held',h.holds_her_hove_to(),h.over_head_order,'| boat',getattr(bt,'away',None),getattr(bt,'hull',''),getattr(bt,'lost',None),getattr(bt,'errand',''),'speed %.1f'%(c.ship.dyn.u*1.94))
    log(c,t,'boat|filled|hove',n=150,who='Harpy')
if m=='guns':
    w=sea(FR); put(w,'merchant brig','france',at(w,90,.2),'bound for Falmouth',name='Ariel'); put(w,'cutter','britain',at(w,270,.3),'bound for Falmouth',name='Archer'); w.submit('heave to'); w.run(61); w.submit('beat to quarters'); w.submit('cast loose the guns'); w.submit('load with round shot'); w.run(1200)
    print([i['words'][:80] for i in w.readings['strangers']['items']],'heading',round(math.degrees(w.ship.heading)%360))
    for o in ('run out the guns','run out the guns','fire a shot across the brig\'s bows','fire a shot across the bows of the cutter','fire a warning shot','fire a shot across her bows',"fire a shot across the Hero's bows","fire a shot across the Archer's bows"): 
        t=w.clock.tick; q(w,o); w.run(120); log(w,t,'guns.f|shot|fired',n=200)
if m=='fill':
    w=sea(FR,crewed={'cap':3}); w.submit('set plain sail'); w.submit('heave to'); w.run(600); W=math.degrees(w.wind.direction_from)%360; print('wind',round(W),'head',round(math.degrees(w.ship.heading)%360))
    for o in ('fill away|steer south','fill away|full and by','fill away|steer north-west','fill away|come up one point','fill away|steer south|steer north','fill away|heave to|steer south','fill away|steer directly into the wind'):
        for x in o.split('|'): q(w,x,n=200); w.run(3)
        w.run(600); print('   => heading',round(math.degrees(w.ship.heading)%360),'hove to','hove_to' in w.ship.extra,'kn %.1f'%(w.ship.dyn.u*1.94)); w.submit('heave to'); w.run(700)
if m=='wine':
    w=sea(CUTTER,at=(50.05,-5.02)); w.run(5); q(w,'take a bearing of the light','take a bearing of the land','take a fix')
if m=='book':
    for sets in ('with the Harpy','with the Harpy and the Nancy','convoy'):
        w=sq(); print('#####',sets)
        if sets=='convoy': wo(w,'convoy: "the trade" of 2 sail under us from Falmouth for Plymouth')
        else: wo(w,f'squadron: "the squadron" of Britain under us {sets}, cruise off the Lizard')
        w.run(300)
        for o in ('make the signal land ho','make the signal No. 11','make the signal: land in sight','make the signal friendly ship','make the signal No. 4','make the signal: the strange sail is a friend'):
            q(w,o,n=560); w.run(5); w.submit('haul down the signal'); w.run(60)
if m=='fill2':
    for course in ('south','north','east','west'):
        for how in (f'fill away and steer {course}',f'fill away|steer {course}'):
            w=sea(FR,crewed={'cap':3}); w.submit('set plain sail'); w.submit('heave to'); w.run(1200)
            for x in how.split('|'): q(w,x,n=170); w.run(3)
            t=w.clock.tick; H=[]
            for i in range(6): w.run(300); H.append(round(math.degrees(w.ship.heading)%360))
            print('   => headings by 5 min',H,'kn %.1f'%(w.ship.dyn.u*1.94)); log(w,t,'filled|failed|wear|tack|helm.(set|steady|order)|course',n=170)
if m=='boat2':
    w=sea(FR,crewed={'cap':3}); b=put(w,'frigate','britain',at(w,90,1.0),'bound for Falmouth',intent='bound for Falmouth',name='Harpy'); w.submit('heave to'); w.run(61); c=b.crew; h=c.captain
    wo(w,'ship "Harpy": order heave to'); w.run(900); mate=next(p for p in c.people.people if p.role in('first lieutenant','second lieutenant','mate','master')).name
    wo(w,f'ship "Harpy": order send the boat to the {w.own.name} with {mate}'); t=c.clock.tick
    for i in range(16): w.run(600); bt=c.dealings.boat; print('  +%d min'%((i+1)*10),'held',getattr(h,'over_head_order',''),h.over_head_until is not None,'| boat away',getattr(bt,'away',None),getattr(bt,'hull',''),getattr(bt,'lost',None),'speed %.1f'%(c.ship.dyn.u*1.94),'apart %.1f nm'%(bearing_and_distance(w.position,c.position)[1]/1852))
    log(c,t,'boat|filled|hove',n=170,who='Harpy')
if m=='settle':
    w=sea(FR,crewed={'cap':3}); w.run(5); w.water.start_seam(400.0,'a seam started in the bow'); t=w.clock.tick
    for i in range(80):
        w.run(300)
        if w.water.state.settling_said: break
    print('settling at',w.clock.tick-t,'tons %.0f'%w.water.state.tons); w.water.stop_leaks(w.clock.tick); q(w,'man the pumps'); w.run(7200); q(w,'the well' ,n=200); w.water.start_seam(400.0,'a seam started again'); w.run(7200); log(w,t,'settl|founder|suck|well.ri',n=200)
if m=='softrock':
    from types import SimpleNamespace as N
    for seq in (((False,8.0),(True,2.0)),((True,2.0),),((True,4.0),(False,1.0))):
        w=sea(FR); w.run(5)
        for rock,kn in seq:
            w.ship.dyn.u=kn/1.943844; w.ship.dyn.v=0.; w.ship.dyn.speed=w.ship.dyn.u; w.ground.grounded=None; w.ground._strike(N(words='She has struck.',bottom='',where='x',depth_m=2.0,to_dict=dict),rock); w.water.leaks()
        w.ground.grounded=None; w.ship.extra.pop('aground',None); print(seq,'afloat:',[(l.words,round(l.t_per_h,2)) for l in w.water.leaks()])
if m=='boat3':
    w=sea(FR,crewed={'cap':3}); b=put(w,'frigate','britain',at(w,90,.35),'bound for Falmouth',intent='bound for Falmouth',name='Harpy'); w.submit('heave to'); w.run(61); c=b.crew; h=c.captain
    wo(w,'ship "Harpy": order heave to'); w.run(600); mate=next(p for p in c.people.people if p.role in('first lieutenant','second lieutenant','mate','master')).name
    print('apart',bearing_and_distance(w.position,c.position)[1]/1852); wo(w,f'ship "Harpy": order send the boat to the {w.own.name} with {mate}'); t=c.clock.tick
    for i in range(20): w.run(600); bt=c.dealings.boat; print('  +%d min'%((i+1)*10),'held',getattr(h,'over_head_order',''),h.over_head_until is not None,'| boat away',getattr(bt,'away',None),getattr(bt,'hull',''),getattr(bt,'lost',None),'speed %.1f'%(c.ship.dyn.u*1.94),'apart %.1f nm'%(bearing_and_distance(w.position,c.position)[1]/1852))
    log(c,t,'boat|filled|hove',n=170,who='Harpy')
if m=='leave':
    from freesail.world import leave
    from freesail.orders.vocabulary import load_vocabulary
    w=sea(FR); V=load_vocabulary()
    for no,g in (('set the royals','set the fore royal'),('set the royals','set the royals'),('set the topgallants','set the main topgallant'),('make all sail','set the fore royal'),('set the royals','make all sail'),('set the studdingsails','set the fore topmast studdingsail'),('take in the royals','take in the main royal'),('reef the topsails','reef the fore topsail'),('heave to','lie to'),('set the fore royal','set the royals'),('furl the courses','furl the mainsail')):
        try: left=leave.still_forbidden(w.ship,V,no,g); print(f'  no: {no} | leave: {g} -> left {left} | each shut:',[leave.is_forbidden(w.ship,V,x,x) for x in left],'| given one free:',not any(leave.is_forbidden(w.ship,V,x,g) for x in left))
        except Exception as e: print('  ',no,g,type(e).__name__,e)
if m=='popes':
    w=sea(FR,crewed={'cap':3}); b=put(w,'merchant brig','britain',at(w,90,.2),'bound for Falmouth',intent='bound for Falmouth',name='Nancy'); w.submit('heave to'); w.run(61)
    print([(p.name,p.role) for p in b.crew.people.people]); 
    for n in {p.name for p in b.crew.people.people}: wo(w,f'say as {n}: "Good day."')
if m=='things':
    w=sea(FR,crewed={'cap':3}); w.run(5)
    for a in ('the captain','the captain'): pass
    for i,n in enumerate(('a letter from the agent','a letter from the Prince','a sealed letter to the French admiral at Rochefort','a letter from his wife','a letter from the port admiral','a letter from Mr Harvey','a grey blanket')): wo(w,f'aboard: put {n} in the cabin',f'give the captain {n}')
    q(w,'go to the cabin','take the letter','take the sixth letter','take the letter from the Prince','read letter No. 2','take the gray blanket','take the sealed letter to the French admiral','read the 9th letter')
if m=='squad2':
    w=sq(); r=wo(w,'squadron: "the trade" of Britain under the Medea with the Harpy, bound for Falmouth' if len(sys.argv)>2 else 'squadron: "the trade" of Britain under the Medea with us, bound for Falmouth'); w.submit('set plain sail'); M=w.vessels.find('Medea'); wo(w,'ship "Medea": order heave to for a watch'); w.submit('heave to'); w.run(600)
    for o in ('make sail','tack','anchor'):
        t=w.clock.tick; wo(w,f'ship "Medea": order make the signal to {o}'); w.run(600); print('##',o,'apart %.1f nm'%(bearing_and_distance(w.position,(M.crew or M).position)[1]/1852),[i['words'][:60] for i in w.readings['strangers']['items']][:3]); log(w,t,'signal.(seen|read)',n=150)
if m=='who':
    from freesail.agents.agent import CAPTAIN
    for actor in (None,'captain','the captain','the officer of the watch','the master',"captain's rule 'on passage'","standing order 'the leg'"):
        for course in ('south','north'):
            w=sea(FR,crewed={'cap':3}); w.submit('set plain sail'); w.submit('heave to'); w.run(1200); w.submit('fill away'); w.run(3)
            e=w.submit(f'steer {course}',**({'actor':actor} if actor else {})); w.run(900); print(actor,'|',course,'->',e.kind,'|',e.text[:190],'| after',round(math.degrees(w.ship.heading)%360))
if m=='model':
    from tests.test_small_things_153 import _her_captain_seated
    from tests.test_knowledge import Fake,call,reply
    from freesail.agents.agent import SamplingPolicy,captain as cs
    from freesail.agents.harness import Harness
    w=sea(FR,crewed={'cap':3}); w.submit('set plain sail'); w.submit('heave to'); w.run(1200)
    pol=SamplingPolicy.in_lockstep(600,'urgent','urgent'); h=Harness(w,cs(pol,36000,world=w),Fake([reply('',call('submit_order',text='fill away')),reply('',call('submit_order',text='steer south')),reply('',call('stand_by',until='eight bells'))])); h.model_name,h.door='the fake','runner'; h.start(); t=w.clock.tick; w.run(900); log(w,t,'fill|steer|tack',n=230)
