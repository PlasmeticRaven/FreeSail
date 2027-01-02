exec(open(__import__('os').environ['S']+'/dz/f.py').read())
from pathlib import Path
from freesail.core import replay as P; from freesail.api.session import ship_factory
F=Path(os.environ['S'])/'dz'
def shut():
    from freesail.world import leave; from freesail.orders.vocabulary import load_vocabulary
    w,f,_=fight(); V=load_vocabulary()
    for no in ('disengage','break off the action','cease firing'):
        print('  after',no,'shut:',{g:leave.is_forbidden(w.ship,V,no,g) for g in ('engage the corvette to larboard','fire as they bear','fire','marines fire at will','load with round shot','tack','disengage')})
if M=='shut': shut()
if M=='intent':
    w,f,_=fight(marines=False); e=w.world_order('captain: cruise for prizes off the Lizard within 10 miles','t'); print(e.text[:120]); go(w,f,120); print('captain',w.captain.state,w.captain.aside,bt(w)); t=w.clock.tick; q(w,'disengage'); tally(w,f,600,'after our disengage'); print('captain',w.captain.state,w.captain.aside); log(w,t,'captain|order.acc|guns|standing',lim=12,n=230)
if M=='musk':
    PN[0]=.035; w,f,_=fight(marines=False,foe_fires=False,open_=False); w.submit('hold your fire'); q(w,'engage the corvette to larboard','marines fire at will','small arms fire at will',n=130); t=w.clock.tick; go(w,f,120); print(bt(w)); q(w,sys.argv[2]); t1=w.clock.tick; go(w,f,300); A=[e for e in w.log if e.tick>=t and e.kind.startswith('action')]; print('musketry lines before',len([e for e in A if e.tick<=t1]),'after',len([e for e in A if e.tick>t1]),bt(w)); [print('   ',e.tick-t,e.kind,e.text[:150]) for e in A[:6]]
if M=='board':
    for act in sys.argv[2].split('|'):
        PN[0]=.01; w,f,_=fight(marines=True,foe_fires=True); go(w,f,20); q(w,'grapple her','away the boarders','board her',n=160); go(w,f,60); from freesail.combat.boarding import fight_of
        fi=fight_of(w.ship); print('  boarding:',fi is not None,fi and {k:str(v)[:50] for k,v in list(vars(fi).items())[:12]}); t=w.clock.tick; q(w,act); r=battery_of(w.ship).rounds_fired
        for _ in range(20): w.run(30)
        print('  then',bt(w),'rounds',battery_of(w.ship).rounds_fired-r); log(w,t,'board|grap|disen|pipe|struck|taken|fight',lim=12,n=200)
if M=='mk':
    w,f,_=fight(); w.run(1)
    if len(sys.argv)>2:
        w.submit(sys.argv[2]); w.run(60)
        if 'pipe' in sys.argv[2]: pass
    P.save_to_file(w,F/f'{sys.argv[3]}.json'); print(bt(w),w.clock.tick,w.log.digest()[:10])
