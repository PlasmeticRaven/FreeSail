exec(open(__import__('os').environ['S']+'/qy/q.py').read())
from tests.test_knowledge import Fake,call,reply
def port(ship): return at_anchor_in(CARRICK_ROAD,ship=f'data/ships/{ship}.yaml')
if M=='way':
    w,s,b,him=quay(); e=w.world_order('captain: bound for Plymouth','t'); print(e.text[:160]); w.run(3*3600); print('   ship off nm %.1f'%(bd(b.position,s.position)[1]/1852),'at anchor',s.at_anchor); st(w,s,him); q(w,'come aboard'); w.run(600); q(w,'where am I'); print('   ',bd(b.position,s.position)[1]/1852)
if M=='water':
    w,s,b,him=quay(); s.dealings.purse.balance_d=24000 if hasattr(s.dealings.purse,'balance_d') else 0; print([k for k in vars(s.dealings.purse)][:8]); e=w.world_order('aboard: the purse holds 20 pounds','t'); print(e.text[:120]); q(w,'hire a waterman'); w.run(4500); st(w,s,him); q(w,'the boat','go to the boat','send the cutter ashore','recall the boat','the boat alongside','go ashore','hoist in the launch'); w.run(3600); st(w,s,him)
if M=='harpy':
    w,s,b,him=quay(sunk=True); o=destination(b.position,160,1500); e=w.world_order(f'ship: a brig-sloop "Harpy" of Britain at 50 8.6 N 5 2.3 W, lying at anchor','t'); print(e.text[:160]); w.run(120); q(w,'go to the market','come alongside the Harpy','come aboard','come alongside the Harpy'); w.run(3000); st(w,s,him); q(w,'where am I')
if M=='prices':
    w=at_anchor_in(CARRICK_ROAD); q(w,'go ashore'); w.run(3000); q(w,'go to the market','the prices','buy 2 tons of coal'); w,s,b,him=quay(); q(w,'go to the market','the prices','buy 2 tons of coal')
if M=='names':
    for ship,oo in (('frigate-36',('send the cutter ashore','send the second cutter ashore','send the barge to the quay','send the jolly boat for the prices','send a pinnace ashore','man the pinnace','away the first cutter','lower the jolly boat','away the boat','send the long-boat ashore','send the gig ashore','send the cutters ashore','send the yawl','send the cutter','send the second launch ashore','send the jolly-boat ashore with the purser','send the 2nd cutter ashore','send the cutter ashore with the purser and the mate')),('three-decker',('send the second launch ashore','send the launch ashore','send the cutter ashore','send the small cutter ashore','send the second launch')),('merchant-brig',('send the long boat ashore','send the long-boat ashore','send the launch ashore','send the jolly boat ashore','send the cutter ashore','send the boat ashore')),('smack',('send the boat ashore','send the yawl ashore','send the launch ashore')),('cutter',('send the punt ashore','send the yawl ashore','send the boat ashore','send the cutter ashore')),('hermaphrodite-brig',('send the yawl ashore','send the longboat ashore','send the long boat ashore'))):
        for o in oo:
            w=port(ship); e=w.submit(o); w.run(400); d=w.dealings.boat; print(ship,'|',o,'->',e.kind,'| goes:',d.boat_name if d.away else None,'|',e.text[:170] if e.kind=='order.rejected' else [x.text[:90] for x in w.log if x.kind in('boat.stands','boat.away')][-1:])
if M=='away':
    w=port('frigate-36'); q(w,'send the launch ashore'); w.run(400); q(w,'send the cutter ashore','send the launch ashore','go to the barge','tow her with the barge','send the boat ashore','the boat'); w.run(7200); st(w,w.own,w.people.captain); 
    q(w,'send the first cutter ashore'); w.run(300); q(w,'recall the boat'); w.run(1800); q(w,'go to the cutter'); w.run(60); s=w.registry and w.__dict__['_own']; q(w,'come alongside'); w.run(300)
    print('-- lost'); q(w,'send the cutter ashore'); w.run(400); q(w,'cut the boat adrift'); w.run(60); q(w,'send the cutter ashore','send the first cutter ashore','send the launch ashore','send the boat ashore','go to the first cutter','the boats'); w.run(600); st(w,w.own,w.people.captain); q(w,'demand a boat of the yard')
if M=='model':
    from freesail.agents.agent import SamplingPolicy,captain as cs; from freesail.agents.harness import Harness
    for orders in (('send the second cutter ashore',),('send the gig ashore',),('send the barge ashore with the purser','send the pinnace ashore')):
        w=port('frigate-36'); pol=SamplingPolicy.in_lockstep(600,'urgent','urgent'); f=Fake([reply('',call('submit_order',text=o)) for o in orders]+[reply('',call('stand_by',until='eight bells'))]); h=Harness(w,cs(pol,36000,world=w),f); h.model_name,h.door='the fake','runner'; h.start(); w.run(900); d=w.dealings.boat; print('##',orders,'goes:',d.boat_name if d.away else None); log(w,0,'order|boat',n=220)
if M=='water2':
    w=at_anchor_in(CARRICK_ROAD,cargo={'purse_pounds':100.0}); s=w.own; him=w.people.captain; w.submit('go to the launch'); w.run(60); w.submit('pull for the quay'); w.run(2400); q(w,'go ashore','hire a waterman'); w.run(4500); st(w,s,him); q(w,'the boat','go to the boat','send the cutter ashore','recall the boat','the boat alongside','the boats','go ashore','tow her with the boat'); w.run(3600); st(w,s,him); log(w,2400,'boat|person')
if M=='harpy2':
    w,s,b,him=quay(sunk=True); e=w.world_order('ship: a brig-sloop "Harpy" of Britain at 50 8.6 N 5 2.3 W, bound for Falmouth, intent: bound for Falmouth','t'); print(e.text[:160]); w.run(120); w.world_order('ship "Harpy": order heave to','t'); w.run(300); q(w,'come aboard','come alongside the Harpy'); w.run(3000); st(w,s,him); q(w,'where am I','go ashore')
if M=='three':
    w=port('three-decker'); type(w.dealings).stance=lambda self,p:'friendly'
    for o in ('send the second launch ashore','send the launch ashore','send the cutter ashore','send the small cutter ashore','send the second cutter with the purser','send the launch'):
        e=w.submit(o); w.run(600); d=w.dealings.boat; print(o,'->',e.kind,d.boat_name if d.away else None,e.text[:120] if 'rej' in e.kind else ''); w.run(7200)
if M=='ship2':
    w=at_anchor_in(CARRICK_ROAD); e=w.world_order('ship: a brig-sloop "Harpy" of Britain at 50 9.3 N 5 2.3 W, bound for Falmouth, intent: bound for Falmouth','t'); w.run(60); w.world_order('ship "Harpy": order heave to','t'); w.run(120); h=w.vessels.find('Harpy'); p=w.people.find('the purser').name
    w.world_order('ship "Harpy": under the orders of the ship','t'); print('nm %.2f'%(bd(w.position,h.position)[1]/1852))
    for o in (f'send the barge to the Harpy with {p}',f'send the second cutter to the Harpy for {p}','send the pinnace to the Harpy',f'send the jolly boat to the Harpy to fetch {p}'):
        t=w.clock.tick; q(w,o); w.run(420); print('     goes',w.dealings.boat.boat_name if w.dealings.boat.away else None,p,w.people.find(p).where,w.people.find(p).hull); w.run(2400)
if M=='host':
    w,s,b,him=quay(go=False); type(s.dealings).stance=lambda self,p:'hostile'; q(w,'go ashore'); st(w,s,him)
if M=='lost':
    w=at_anchor_in(CARRICK_ROAD); q(w,'veer the cutter astern'); w.run(900); q(w,'the boat','cut the boat adrift'); w.run(60); q(w,'send the cutter ashore','send the first cutter ashore','send the launch ashore','go to the first cutter','go to the barge','send the boat ashore'); w.run(500); print('  goes',w.dealings.boat.boat_name if w.dealings.boat.away else None); q(w,'demand a boat of the yard')
