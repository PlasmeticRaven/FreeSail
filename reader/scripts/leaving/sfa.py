exec(open(__import__('os').environ['S']+'/dz/f.py').read())
from freesail.evolutions import action_scripts as AS
def pc(w): return getattr(AS,'parts_cleared',lambda s:s.extra.get('cleared'))(w.ship)
def boat(w):
    from freesail.world.boats import errands_boat
    b=errands_boat(w.ship); return b and (b.name,b.towed)
def stt(w): return 'cleared',pc(w),'boat towed',boat(w),'guns loose',sum(g.cast_loose for g in w.ship.guns.values()),'loaded',sum(g.loaded is not None for g in w.ship.guns.values()),'quarters',w.ship.extra['quarters'].at_quarters
L='secur|clear|bulkhead|galley|decks|hoisted in|quarters|guns\\.|left off|struck'
def solo(wind=6,way=1.0):
    w=_sea_at(49.5,-5.5,FR,datetime(1805,6,12,10,0),weather=[{'at':datetime(1805,6,12,10,0).isoformat(),'from_deg':350,'knots':float(wind)}],sea=True); w.submit('heave to'); w.run(300); return w
if M=='whole':
    w=solo(); print(stt(w)); t=w.clock.tick; q(w,'clear for action'); w.run(1100); q(w,'cast loose the guns','load with round shot','serve out the small arms','marines fire at will'); w.run(900); print(stt(w)); t=w.clock.tick; q(w,'secure from action'); w.run(1500); print(stt(w),bt(w)); log(w,t,L,lim=14); q(w,'secure from action','clear for action','the guns',n=300)
if M=='fight':
    w,f,_=fight(); go(w,f,120); t=w.clock.tick; r=battery_of(w.ship).rounds_fired; q(w,'secure from action'); tally(w,f,120,'the first two minutes'); tally(w,f,600,'after'); print(stt(w)); log(w,t,L,lim=14); go(w,f,500); print(stt(w)); q(w,'beat to quarters','engage the corvette to larboard',n=400)
if M=='mid':
    for at_ in (60,300):
        w,f,_=fight(); go(w,f,60); q(w,'cease firing','secure from action'); go(w,f,at_); t=w.clock.tick; print('## beaten to quarters again',at_,'s after it'); q(w,'beat to quarters','cast loose the guns','engage the corvette to larboard','fire as they bear',n=260); tally(w,f,300,'five minutes'); tally(w,f,900,'twenty'); print(stt(w)); log(w,t,L,lim=16)
if M=='both':
    w=solo(); q(w,'clear for action'); w.run(450); print(stt(w)); q(w,'secure from action'); w.run(100); q(w,'clear for action'); w.run(1200); print(stt(w)); q(w,'secure from action'); w.run(400); q(w,'belay securing from action','belay that'); w.run(60); print(stt(w)); q(w,'secure from action'); w.run(1200); print(stt(w)); log(w,300,L,lim=40,n=120)
if M=='forms':
    w=solo(); q(w,'beat to quarters',n=40); w.run(100)
    for o in ('secure from action','secure from quarters','secure the ship from action','stand down from action','stand down from quarters','un-clear for action','unclear for action','put up the bulkheads','put the bulkheads up','up bulkheads','beat the retreat','secure from action stations','stand down','secure','light the galley fire','retreat from quarters','secure her from action','secure the guns from action'): e=w.submit(o); print('  ',o,'->',e.kind,e.text[:170])
if M=='rules':
    w,f,_=fight(); w.world_order('captain: cruise for prizes off the Lizard within 10 miles','t'); PN[0]=.12; t=w.clock.tick
    for _ in range(30):
        go(w,f,60)
        if w.captain.state!='engaging' and w.clock.tick-t>120: break
    print(w.captain.state,w.clock.tick-t); w.run(1500); print(stt(w),w.captain.state); log(w,t,'order.acc.*(secur|cease|quarters)|secured_from|ship.cleared|struck',lim=12)
if M=='boataway':
    w=solo(); q(w,'clear for action'); w.run(1100); print(stt(w)); q(w,'cut the boat adrift'); q(w,'secure from action'); w.run(1400); print(stt(w)); log(w,1400,L+'|boat',lim=12)
if M=='saves':
    from pathlib import Path; import shutil
    from freesail.core import replay as P; from freesail.api.session import ship_factory
    F=Path(os.environ['S'])/'dz'; n=sys.argv[3]
    if sys.argv[2]=='mk': # a cleared ship; optionally in the middle of securing
        w=solo(); w.submit('clear for action'); w.run(1100)
        if n!='tr': w.submit('secure from action'); w.run(int(sys.argv[4]))
        P.save_to_file(w,F/f'{n}.json'); print(stt(w)); w.run(1500); print('on',stt(w),w.log.digest()[:10])
    else:
        for how in('checkpoint','replay'):
            g_=F/f'{n}-{how}.json'; shutil.copy(F/f'{n}.json',g_); shutil.copy(P.checkpoint_path(F/f'{n}.json'),P.checkpoint_path(g_)) if how=='checkpoint' else P.checkpoint_path(g_).unlink(missing_ok=True)
            try: g,r=P.load_report(g_,ship_factory)
            except Exception as e: print(how,'NOT LOADED',type(e).__name__,str(e)[:300]); continue
            print(how,r.how,str(r.words)[:330]); t=g.clock.tick
            if n=='tr': q(g,'secure from action',n=160)
            g.run(1500); print('   ',stt(g),g.log.digest()[:10]); log(g,t,L,lim=9) if n=='tr' else 0
if M=='back':  # a captain by the rules, cleared for action: the enemy draws off and comes back
    w,f,_=fight(marines=False); w.world_order('captain: cruise for prizes off the Lizard within 10 miles','t'); PN[0]=.3; go(w,f,60); print(stt(w)[:2],w.captain.state)
    PN[0]=4.0; t=w.clock.tick
    for _ in range(40):
        go(w,f,20)
        if w.captain.state!='engaging': break
    print('drawn off',w.clock.tick-t,w.captain.state); go(w,f,int(sys.argv[2])); PN[0]=.12; t2=w.clock.tick; r=battery_of(w.ship).rounds_fired; h=battery_of(f.crew.ship).rounds_fired; f.crew.submit('engage the frigate to starboard'); first=None; killed=sum(1 for e in w.log if 'killed' in e.text)
    for i in range(60):
        go(w,f,20)
        if first is None and battery_of(w.ship).rounds_fired>r: first=w.clock.tick-t2
        if w.ship.extra.get('struck') or f.crew.ship.extra.get('struck'): break
    print('BACK after',sys.argv[2],'s: our first gun at',first,'| ours',battery_of(w.ship).rounds_fired-r,'hers',battery_of(f.crew.ship).rounds_fired-h,'| she struck',bool(f.crew.ship.extra.get('struck')),'we struck',bool(w.ship.extra.get('struck')),'at',w.clock.tick-t2); log(w,t,'order.acc.*(secur|cease|quarters|cast)|secured_from|follow|cast_loose|struck|captain.state',lim=18,n=190)
if M=='boatnote':
    w,f,_=fight(); log(w,0,'launch|boats',lim=6,n=200); t=w.clock.tick; q(w,'secure from action'); go(w,f,1300); log(w,t,'launch|boats|secured_from',lim=6,n=200); print(stt(w),w.ship.extra.get('cleared_boat'))
if M=='sail':
    first=sys.argv[2]
    for o in ('tack','wear','heave to','set the topgallants','reef the topsails','furl the mainsail','let go the best bower','hoist out the launch','hoist in the launch','send the boat to the Harpy','sound the well','man the pumps','stop the leak','lower the boat','beat to quarters','load with grape','get the boarders ready'):
        w=_sea_at(49.5,-5.5,FR,datetime(1805,6,12,10,0),weather=[{'at':datetime(1805,6,12,10,0).isoformat(),'from_deg':250,'knots':12.0}],sea=True); w.submit('set plain sail'); w.run(900); w.submit('clear for action'); w.run(1100 if first!='clear for action' else 1); 
        if first!='clear for action': w.submit(first); w.run(200)
        t=w.clock.tick; e=w.submit(o); st=None
        for i in range(70):
            w.run(20); L_=[x for x in w.log if x.tick>=t and x.kind=='evolution.waiting']; D=[x.tick-t for x in w.log if x.tick>t and x.kind=='evolution.started']
            if D or e.kind=='order.rejected': break
        print('  ',first,'|',o,'->',e.kind,'begun at',D[:1],'|',(L_[0].text if L_ else e.text if 'rej' in e.kind else '')[:130])
