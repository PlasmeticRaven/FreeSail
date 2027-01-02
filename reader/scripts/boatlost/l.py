exec(open(__import__('os').environ['S']+'/qy/q.py').read())
from freesail.api.session import make_world,ship_factory; from freesail.core.world import Scenario; from freesail.core import replay as P; from datetime import datetime; import shutil
FR='data/ships/frigate-36.yaml'
def port(ship='frigate-36',**k): return at_anchor_in(CARRICK_ROAD,ship=f'data/ships/{ship}.yaml',**k)
def bs(w): s=w.players if hasattr(w,'players') else w.own; d=s.dealings.boat; return dict(rec=(d.boat_id,d.lost,d.away,d.hull),lost=list((s.ship.extra.get('boats_lost') or {})),towed=[b.id for b in s.ship.spec.boats if getattr(b,'towed',0)],drag='boat_in_tow' in s.ship.extra)
def home(w,n=60):
    for _ in range(n):
        if not w.dealings.boat.away: return
        w.run(120)
if M=='names':
    for o in ('send the launch ashore','send the first cutter ashore','send the second cutter ashore','send the barge ashore','send the pinnace ashore with the purser','send the jolly boat ashore for the prices','send the boat ashore','go to the launch','go to the barge','go to the jolly boat','go to the boat','veer the boat astern','veer the launch astern','veer the cutter astern','hoist out the barge','hoist out the launch','hoist in the launch','cut the boat adrift','cut the launch adrift','cut the barge adrift','lay out a kedge','tow her with the launch','tow her with the boat','tow her with the barge','buy 2 tons of coal','the boat','the boats','clear for action'):
        w=port(cargo={'purse_pounds':200.0}); w.submit('cut the boat adrift'); w.run(1); t=w.clock.tick; e=w.submit(o); w.run(700); print(o,'->',e.kind,'|',e.text[:210] if e.kind!='order.accepted' else [x.text[:110] for x in w.log if x.tick>=t and 'boat' in x.text.lower()+x.kind and x.kind!='order.accepted'][:2],'|',bs(w))
if M=='chain':  # all of them one by one, then the yard for all
    w=port(cargo={'purse_pounds':400.0}); 
    for i in range(7):
        q(w,'veer the boat astern'); w.run(700); q(w,'cut the boat adrift'); w.run(5); print('  ',bs(w)); q(w,'the boat',n=300)
    q(w,'the boats','send the boat ashore','go to the boat','lay out a kedge','clear for action',n=420); w.run(1500)
    for i in range(7): q(w,'demand a boat of the yard')
    print(w.purse.pounds); w.run(2*86400+3600); print(bs(w)); q(w,'the boats','the boat','send the launch ashore',n=420); log(w,t:=w.clock.tick-3*86400,'boat|yard',n=170)
if M=='manned':  # the barge swamped or lost with him in her, the launch whole
    w=port(); q(w,'go to the barge'); w.run(120); s=w.players if hasattr(w,'players') else w.own; from freesail.world.boats import lose_boat; h=[x for x in w.hulls.values() if B.is_boat(x)]; print(len(h)); q(w,'come alongside'); w.run(300); q(w,'send the barge ashore'); w.run(300); print(w.world_order('aboard: the boat gone adrift','t').text[:200]); w.run(5); print(bs(w)); q(w,'the boat','the boats','go to the launch'); w.run(60); print(bs(w)); q(w,'come alongside'); w.run(300); q(w,'the boat','send the boat ashore'); w.run(300); print(bs(w)); home(w); q(w,'the boat','the boats')
if M=='yardmid': # a boat out while the yard's comes; two lost, one demanded
    w=port(cargo={'purse_pounds':300.0}); q(w,'cut the launch adrift','demand a boat of the yard','demand a boat of the yard'); w.run(3600); q(w,'veer the barge astern'); w.run(700); q(w,'cut the barge adrift','the boats'); w.run(47*3600-300); q(w,'send the pinnace ashore'); w.run(900); print(bs(w)); w.run(3600); print(bs(w)); q(w,'the boat','the boats','demand a boat of the yard'); w.run(2*86400+600); q(w,'the boat','the boats'); print(bs(w),w.purse.pounds)
if M=='clear': # cleared, the launch astern cut adrift, secured; cleared again
    from freesail.evolutions import action_scripts as AS
    for before in (0,1):
        w=make_world(7,FR,Scenario(start_time=datetime(1805,6,12,10,0),position={'lat_deg':49.5,'lon_deg':-5.5},region='channel-west',ports=['falmouth'],wind_from_deg=270,wind_speed_kn=8)); w.submit('heave to'); w.run(300); print('## lost before the clearing' if before else '## cut adrift after it')
        if before: q(w,'cut the boat adrift')
        q(w,'clear for action'); w.run(1300); print(bs(w),AS.parts_cleared(w.ship))
        if not before: q(w,'cut the boat adrift')
        t=w.clock.tick; q(w,'secure from action'); w.run(1500); print(bs(w),AS.parts_cleared(w.ship)); q(w,'clear for action'); w.run(1300); print(bs(w)); q(w,'secure from action'); w.run(1500); print(bs(w),AS.parts_cleared(w.ship)); q(w,'the boat'); log(w,0,'step|secured_from|order.rej',n=210)
if M=='rules': # the rules' captain, the launch lost, bound into port with goods / a prize
    w=make_world(7,FR,Scenario(start_time=datetime(1805,6,12,10,0),position={'lat_deg':50.05,'lon_deg':-5.05},region='channel-west',ports=['falmouth'],wind_from_deg=200,wind_speed_kn=10)); w.run(60); w.submit('cut the boat adrift'); print(w.world_order('captain: bound for Falmouth','t').text[:150]); 
    for _ in range(36): w.run(1200)
    print(bs(w),w.captain.state); log(w,0,'boat|yard|order.rej',n=190)
def sea(ship='frigate-36',wind=8,**k): 
    w=make_world(7,f'data/ships/{ship}.yaml',Scenario(start_time=datetime(1805,6,12,10,0),position={'lat_deg':49.5,'lon_deg':-5.5},region='channel-west',ports=['falmouth'],wind_from_deg=270,wind_speed_kn=wind,crewed={'cap':9},**k)); w.submit('heave to'); w.run(400); return w
if M=='ship': # boats to another ship: letters, persons, hands, a prize crew
    for lost in (0,1,2):
        w=sea(); print('## lost',lost); [ (B.lose_boat(w,w.own,'cut adrift')) for _ in range(lost)]; print(w.world_order('ship: a brig-sloop "Harpy" of Britain at 49 30.3 N 5 29.8 W, bound for Falmouth, intent: bound for Falmouth','t').text[:90]); w.run(60); w.world_order('ship "Harpy": order heave to','t'); w.world_order('ship "Harpy": under the orders of the ship','t'); w.run(120)
        for o in ('send the boat to the Harpy','send the launch to the Harpy with the purser','send the pinnace to the Harpy with the mate','transfer ten hands from the Amazon to the Harpy'):
            q(w,o); w.run(420); print('    ',bs(w)['rec']); home(w); w.run(60)
if M=='prize':
    for lost in (0,1,2):
        w=sea(); print('## lost',lost); [ (B.lose_boat(w,w.own,'cut adrift')) for _ in range(lost)]; w.world_order('ship: a merchant brig "Ariel" of France at 49 30.3 N 5 29.8 W, bound for Brest, intent: bound for Brest','t'); w.run(60); w.world_order('ship "Ariel": order heave to','t'); w.run(60); v=w.vessels.find('Ariel'); print(w.world_order('ship "Ariel": strikes her colours','t').text[:120]); v.crew.submit('strike the colours'); w.run(60); q(w,'take possession of the Ariel','send a prize crew of eight hands to the Ariel under the mate'); w.run(900); print('    ',bs(w)['rec']); home(w); log(w,400,'prize|boat',n=150)
if M=='brig2': # two boats, both lost at sea; readings; the served list
    from freesail.api import queries
    for ship in ('merchant-brig','cutter'):
        w=port(ship,cargo={'purse_pounds':200.0}); print('##',ship,[b.id for b in w.ship.spec.boats]); q(w,'cut the boat adrift'); w.run(3); q(w,'the boat'); print(queries.snapshot(w).get('boats')); q(w,'veer the boat astern'); w.run(700); q(w,'cut the boat adrift'); w.run(3); q(w,'the boat','the boats','send the boat ashore','hoist in the boat',n=400); print(queries.snapshot(w).get('boats')); q(w,'demand a boat of the yard'); w.run(2*86400+700); q(w,'the boat','the boats','send the boat ashore'); print(bs(w))
if M=='sv':
    F=Path(os.environ['S'])/'bl'; n=sys.argv[3]
    if sys.argv[2]=='mk':
        w=port(cargo={'purse_pounds':200.0}); q(w,'cut the boat adrift')
        if 'y' in n: w.run(600); q(w,'demand a boat of the yard'); w.run(600)
        if 'b' in n: w.run(60); q(w,'send the barge ashore')
        w.run(600); P.save_to_file(w,F/f'{n}.json'); print(bs(w)); w.run(1800); print('on',bs(w),w.log.digest()[:8])
    else:
        for how in('checkpoint','replay'):
            g_=F/f'{n}-{how}.json'; shutil.copy(F/f'{n}.json',g_); shutil.copy(P.checkpoint_path(F/f'{n}.json'),P.checkpoint_path(g_)) if how=='checkpoint' else P.checkpoint_path(g_).unlink(missing_ok=True)
            w,r=P.load_report(g_,ship_factory); print('##',n,how,r.how,str(r.words)[:420]); print(bs(w)); 
            if 'd' not in n: w.run(1800); print('on',bs(w),w.log.digest()[:8])
            q(w,'the boat','demand a boat of the yard','send the pinnace ashore'); w.run(2*86400+900); q(w,'the boat','the boats'); print(bs(w),w.purse.pounds)
def sail(wind=5): 
    w=make_world(7,FR,Scenario(start_time=datetime(1805,6,12,10,0),position={'lat_deg':49.5,'lon_deg':-5.5},region='channel-west',ports=['falmouth'],wind_from_deg=270,wind_speed_kn=wind,crewed={'cap':9})); w.submit('set plain sail'); w.run(1200); w.submit('steer north by west'); w.run(300); return w
if M=='clear2':
    from freesail.evolutions import action_scripts as AS
    for before in (0,1):
        w=sail(); print('## lost before' if before else '## adrift after the clearing')
        if before: q(w,'cut the boat adrift')
        q(w,'clear for action'); w.run(1400); print(bs(w),AS.parts_cleared(w.ship))
        if not before: q(w,'cut the boat adrift')
        q(w,'heave to'); w.run(200); q(w,'secure from action'); w.run(1600); print(bs(w),AS.parts_cleared(w.ship)); q(w,'the boat'); log(w,1400,'step|secured_from|order.rej|boat',n=210)
if M=='prize2':
    for lost in (0,1,6):
        w=sail(8); print('## lost',lost); [ (B.lose_boat(w,w.own,'cut adrift')) for _ in range(lost)]; w.submit('heave to'); w.run(200); p=destination(w.position,0,700); e=w.world_order(f'ship: a merchant brig "Ariel" of France at {int(p.lat_deg)} {(p.lat_deg%1)*60:.2f} N {int(-p.lon_deg)} {(-p.lon_deg%1)*60:.2f} W, bound for Falmouth, intent: bound for Falmouth','t'); print(e.text[:200]); w.run(60); v=w.vessels.find('Ariel'); w.world_order('ship "Ariel": order heave to','t'); w.run(120); print(v.crew.submit('strike the colours').text[:100]); w.run(60); 
        for o in ('take possession of the Ariel','send a prize crew of eight hands to the Ariel','transfer eight hands from the Amazon to the Ariel'):
            q(w,o); w.run(300); print('    ',bs(w)['rec']); home(w)
        log(w,1900,'prize|boat|transfer',n=170)
if M=='rulesport':
    for lost in (0,1):
        w=port('merchant-brig',cargo={'purse_pounds':200.0}); 
        if lost: q(w,'cut the boat adrift')
        t=w.clock.tick; print(w.world_order('captain: trade to Plymouth','t').text[:200]); [w.run(1200) for _ in range(20)]; print('lost',lost,bs(w),w.captain.state,w.purse.pounds); log(w,t,'order.acc|boat|order.rej|market',n=130)
def struck(lost,nation='France',rules=False,strike=True):
    w=sail(8); [ (B.lose_boat(w,w.own,'cut adrift')) for _ in range(lost)]; w.submit('heave to'); w.run(200); p=destination(w.position,0,700); w.world_order(f'ship: a merchant brig "Ariel" of {nation} at {int(p.lat_deg)} {(p.lat_deg%1)*60:.2f} N {int(-p.lon_deg)} {(-p.lon_deg%1)*60:.2f} W, bound for Falmouth, intent: bound for Falmouth','t'); w.run(60); v=w.vessels.find('Ariel'); w.world_order('ship "Ariel": order heave to','t'); w.run(120)
    if strike: v.crew.submit('strike the colours'); w.run(60)
    return w,v
if M=='prize3':
    w,v=struck(1); q(w,'the boat','take possession of the Ariel'); w.world_order('the sea is slight','t')
    print('-- after the barge has been out and home'); 
    q(w,'go to the barge'); w.run(60); q(w,'come alongside'); w.run(400); print(bs(w)); q(w,'take possession of the Ariel'); w.run(60); print(bs(w)['rec'])
    print('-- taken, then the launch lost'); w,v=struck(0); q(w,'take possession of the Ariel'); w.run(900); home(w); B.lose_boat(w,w.own,'cut adrift'); w.run(5); q(w,'take the prisoners aboard','transfer two hands from the Ariel to the Amazon','send the prize to Falmouth'); print(bs(w)['rec'])
    print('-- a neutral searched'); w,v=struck(1,'Denmark',strike=False); q(w,'examine the papers of the Ariel','search the Ariel','board the Ariel'); print(bs(w)['rec'])
if M=='prules':
    for lost in (0,1):
        w,v=struck(lost); t=w.clock.tick; print('## lost',lost,w.world_order('captain: cruise for prizes off the Lizard within 40 miles','t').text[:100]); w.run(3600); print('taken',[e.text[:110] for e in w.log if e.kind=='prize.taken'],w.captain.state); log(w,t,'order.(acc|rej).*|prize|boat',n=150)
if M=='more':
    from freesail.evolutions import action_scripts as AS
    print('-- cleared with way on, the launch lost first'); w=make_world(7,FR,Scenario(start_time=datetime(1805,6,12,10,0),position={'lat_deg':49.5,'lon_deg':-5.5},region='channel-west',ports=['falmouth'],wind_from_deg=270,wind_speed_kn=6,initial_heading_deg=0) if 'initial_heading_deg' in Scenario.__dataclass_fields__ else Scenario(wind_speed_kn=6.0)); w.submit('set topsails'); w.run(900); print(w.readings.words('speed')); q(w,'cut the boat adrift','clear for action'); w.run(1400); print(bs(w),[e.text[:170] for e in w.log if 'the ship is clear' in e.text.lower()]); q(w,'cut the boat adrift'); w.run(5); print(bs(w)); t=w.clock.tick; q(w,'heave to'); w.run(300); q(w,'secure from action'); w.run(1700); print(bs(w),AS.parts_cleared(w.ship)); log(w,t,'step|secured|boat',n=200); q(w,'the boat')
    print('-- cleared, the barge out, then secured with her there'); w=make_world(7,FR,Scenario(wind_speed_kn=6.0)); w.submit('set topsails'); w.run(900); q(w,'cut the boat adrift','clear for action'); w.run(1400); print(bs(w)); t=w.clock.tick; q(w,'heave to'); w.run(300); q(w,'secure from action'); w.run(1700); print(bs(w),AS.parts_cleared(w.ship)); log(w,t,'step|secured|boat',n=200)
if M=='tow':
    w=make_world(7,FR,Scenario(wind_speed_kn=0.5)); w.run(300); q(w,'tow her with the boat'); w.run(900); print(bs(w)); q(w,'cut the boat adrift'); w.run(30); print(bs(w)); q(w,'belay the tow','cast off the tow','the boat'); w.run(1500); print(bs(w)); q(w,'cut the boat adrift'); w.run(5); q(w,'tow her with the launch','tow her with the barge'); w.run(900); print(bs(w)); q(w,'the boat','tow her with the boat')
if M=='stove': # towed barge stove by a shot; the launch lost
    w=port(); q(w,'cut the boat adrift','veer the boat astern'); w.run(800); w.ship.extra['boats_stove']=('barge',); w.run(3); print(bs(w)); q(w,'the boat','the boats','send the boat ashore'); w.run(300); print(bs(w))
    w=port(); w.ship.extra['boats_stove']=('launch',); print('-- launch stove on the booms'); q(w,'the boat','send the boat ashore','veer the boat astern','lay out a kedge'); print(bs(w))
if M=='swamp':
    from tests.test_boat_in_a_sea import _falmouth,_sea
    w,ship=_falmouth(); q(w,'go to the launch'); _sea(w,'very heavy'); w.run((B.LIVES_MIN+1)*60); _sea(w,'moderate'); print(list(ship.ship.extra.get('boats_lost') or {}),ship.dealings.boat.boat_id,w.people.captain.where); q(w,'the boats','the boat','go to the jolly boat','where am i')
if M=='tow2':
    w=sail(0.5); q(w,'furl all sail'); w.run(600); q(w,'cut the boat adrift'); w.run(5); q(w,'tow her with the launch','tow her with the boat'); w.run(1200); print(bs(w)); q(w,'the boat','cast off the tow','stop towing','recall the boat'); w.run(900); print(bs(w)); q(w,'the boat'); log(w,2000,'boat|tow',n=150)
if M=='prize4':
    def take(w): 
        q(w,'take possession of the Ariel'); w.run(5); q(w,'take the prisoners aboard'); print('     ',bs(w)['rec'],bs(w)['lost'])
    for n in (0,1,5,6): print('## lost',n); w,v=struck(n); take(w)
    print('## taken, then all lost: prisoners, burning'); w,v=struck(0); q(w,'take possession of the Ariel'); w.run(5); [B.lose_boat(w,w.own,'cut adrift') for _ in range(6)]; q(w,'take the prisoners aboard','burn the prize')
    print('## one lost: burning'); w,v=struck(1); take(w); q(w,'burn the prize')
    print('## the barge out on an errand to the Harpy, lost on the way, the launch lost before'); 
    for before in (0,1):
        w,v=struck(before); p=destination(w.position,180,900); w.world_order(f'ship: a brig-sloop "Harpy" of Britain at {int(p.lat_deg)} {(p.lat_deg%1)*60:.2f} N {int(-p.lon_deg)} {(-p.lon_deg%1)*60:.2f} W, bound for Falmouth, intent: bound for Falmouth','t'); w.run(30); w.world_order('ship "Harpy": order heave to','t'); w.run(30); q(w,'send the barge to the Harpy with the purser'); w.run(400); print('     ',bs(w)['rec']); q(w,'take possession of the Ariel'); print(w.world_order('aboard: the boat gone adrift','t').text[:130]); w.run(5); print('     ',bs(w)['rec'],bs(w)['lost']); take(w); q(w,'the boat','the boats',n=420)

if M=='rejoin':
    for n in (0,1,2,6):
        w=sail(8); w.submit('heave to'); w.run(200); [B.lose_boat(w,w.own,'stove') for _ in range(n)]; p=destination(w.position,0,700); w.world_order(f'ship: a brig-sloop "Harpy" of Britain at {int(p.lat_deg)} {(p.lat_deg%1)*60:.2f} N {int(-p.lon_deg)} {(-p.lon_deg%1)*60:.2f} W, bound for Falmouth, intent: bound for Falmouth','t'); w.run(30); w.world_order('ship "Harpy": order heave to','t'); w.world_order('ship "Harpy": under the orders of the ship','t'); w.run(60); print('## lost',n,bs(w)['lost'])
        for o in ('send the launch to the Harpy with ten hands','send the boat to the Harpy with ten hands','send the boat to the Harpy with the purser','send the pinnace to the Harpy for the purser','send the jolly boat to the Harpy with four hands'):
            e=w.submit(o); w.run(300); print('   ',o,'->',e.kind,e.text[:150] if 'rej' in e.kind else '','| out',bs(w)['rec']); home(w); w.run(30)
        print('   after:',bs(w)['rec'],bs(w)['lost'])
if M=='walls':
    from freesail.world import stands as ST; from freesail.evolutions import action_scripts as AS
    w=sail(8); w.submit('heave to'); w.run(200); last=None
    def go_(n):
        global last
        for _ in range(n):
            w.run(1); d=ST.bulkheads_down(w.ship)
            if d!=last: print('   view: walls','down' if d else 'up','at',w.clock.tick,'| log:',[(e.tick,e.text[:50]) for e in w.log if 'ulkheads' in e.text and 'evolution.step'==e.kind][-1:]); last=d
    go_(1); q(w,'clear for action'); go_(1300); q(w,'secure from action'); go_(1500); print('-- left off half way'); q(w,'clear for action'); go_(450); q(w,'belay clearing for action'); go_(60); print(AS.parts_cleared(w.ship)); f=Path(os.environ['S'])/'bl/walls.json'; P.save_to_file(w,f)
    for h in (0,1):
        if h: P.checkpoint_path(f).unlink()
        g,r=P.load_report(f,ship_factory); print('   saved:',r.how,ST.bulkheads_down(g.ship),AS.parts_cleared(g.ship))
    q(w,'secure from action'); go_(900)
