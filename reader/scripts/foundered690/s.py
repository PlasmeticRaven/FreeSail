import sys,os,json,shutil,re; sys.path.insert(0,os.getcwd()); M=sys.argv[1]; A=sys.argv[2:]
from pathlib import Path
from datetime import datetime
from freesail.core.world import World; from freesail.world.water import WaterState
from freesail.core import replay as P; from freesail.api.session import ship_factory,make_world
from freesail.agents import Fake,Harness,SamplingPolicy,call,reply
from freesail.agents import agent as AG
from freesail.world.hulls import gone
from freesail.world.knowledge import players_person
from tests.test_boat_hull import CARRICK_ROAD,at_anchor_in
from tests.test_crews import hove_to_world
F=Path(os.environ['S'])/'fo'
SINK={'ashore':(2400,'first'),'aboard':(300,'first'),'left':(300,'first'),'off':(300,'first'),'cap':(300,'first'),'bell':(300,'first'),'other':(900,'X'),'offleft':(300,'first'),'none':(0,''),'sing':(300,'first')}
def patch(at,who):
    whole=World._second
    def f(self):
        whole(self)
        if at and self.is_followed and self.clock.tick==at:
            h=self.first_hull if who=='first' else (self.vessels.find(who).crew)
            with self.as_hull(h): h.water._founder(WaterState(),at)
    World._second=f
def q(w,*o,n=150):
    for x in o: e=w.submit(x); print(f'   > {x} -> [{e.kind}] {e.text[:n]}')
def seat(w,name,script,loop=True,secs=600):
    st=AG.STATION_FACTORIES[name](SamplingPolicy.in_lockstep(secs),world=w); h=Harness(w,st,Fake(script,loop=True)); h.model_name,h.door='the fake','runner'; h.start(); return h
def sb(u): return reply('',call('stand_by',until=u))
def mk(n):
    at,who=SINK[n]; patch(at,who)
    if n=='ashore': w=at_anchor_in(CARRICK_ROAD); w.submit('go ashore'); w.run(3000-w.clock.tick); return w
    w=hove_to_world()
    if n=='other':
        w.world_order('ship: a brig-sloop "X" of Britain at 49 30.3 N 5 29.8 W, bound for Falmouth, intent: bound for Falmouth','t'); w.run(60); w.world_order('ship "X": order heave to','t'); w.run(60); print(w.world_order('ship "X": order send the boat to the Amazon with the purser','t').text[:150]); w.run(4000-w.clock.tick); return w
    w.submit('standing order "the bell": at two bells then set the jib')
    if n=='off' or n=='offleft': w._h=seat(w,AG.OFFICER,[reply('',call('submit_order',text='say all is well')),sb('a glass'),reply('',call('submit_order',text='set the jib')),sb('eight bells'),reply('',call('submit_order',text='brace the main yard square')),sb('two bells')])
    if n=='cap': w._h=seat(w,'captain' if 'captain' in AG.STATION_FACTORIES else AG.OFFICER,[reply('',call('submit_order',text='say steady')),sb('a glass'),reply('',call('submit_order',text='clear for action')),sb('a notable event')])
    if n=='bell': w._h=seat(w,AG.OFFICER,[sb('eight bells')],secs=36000)
    w.run(1500-w.clock.tick); q(w,'clear for action','set the topsails','say good night','go below'); w.run(1500)
    if n in('left','offleft'): q(w,'go to the boat','out oars','give way'); w.run(600)
    return w
SINK.update({'wake':(300,'first'),'wakecap':(300,'first'),'note':(300,'first')})
_mk=mk
def mk(n):
    if n not in('wake','wakecap','note'): return _mk(n)
    patch(300,'first'); w=hove_to_world(); nm='captain' if n=='wakecap' else AG.OFFICER
    w._h=seat(w,nm,[sb('five bells'),sb('five bells'),reply('',call('submit_order',text='say five')),sb('six bells'),reply('',call('submit_order',text='say six')),sb('eight bells'),reply('',call('submit_order',text='say eight')),sb('the land is in sight')],secs=36000); w.run(8000); return w
SINK.update({'tide':(1200,'first'),'tidel':(1200,'first'),'tideseat':(1200,'first')})
_mk2=mk
def mk(n):
    if not n.startswith('tide'): return _mk2(n)
    patch(1200,'first'); w=at_anchor_in(CARRICK_ROAD)
    if n=='tideseat': w._h=seat(w,AG.OFFICER,[sb('eight bells')],secs=36000)
    w.run({'tide':9000,'tidel':33000,'tideseat':20000}[n]-w.clock.tick); return w
def seats(w):
    o=[]
    for hl in {id(w.first_hull):w.first_hull,**{id(h):h for h in w.hulls.values()}}.values():
        for k,h in hl.agents.items():
            a=getattr(h,'agent',h); tr=getattr(h,'transcript',None) or []; sb_=getattr(a,'standing_by',None) or getattr(a,'stand_by',None)
            o.append((k,type(h).__name__,'released',a.released,'replies',len(tr),'at',[t.get('tick') for t in tr][-9:],'stands by',getattr(sb_,'words',sb_),'turns',getattr(h,'turns_ended',None)))
    return o
def st(w):
    f=w.first_hull; him=players_person(w); return dict(tick=w.clock.tick,gone=gone(f),foundered=f.ship.extra.get('foundered'),him=(him.aboard,str(him.hull),him.ashore_at) if him else None,followed=str(w.followed),lines=len(f.log),seats=seats(w))
def dig(w): return [h.log.digest()[:8] for h in [w.first_hull]]
if M=='mk':
    for n in A[1:]:
        import subprocess
        if len(A)>2: subprocess.run([sys.executable,__file__,'mk',A[0],n]); continue
        w=mk(n); print('##',A[0],n,st(w)); P.save_to_file(w,F/f'{A[0]}-{n}.json'); t=w.clock.tick; w.run(3600); print('  an hour on',st(w),dig(w)); json.dump([(e.tick,e.kind,e.text) for e in w.first_hull.log],open(F/f'{A[0]}-{n}.log','w'))
if M=='open':
    n=A[1]; src=F/f'{A[0]}-{n}.json'; at,who=SINK[n]; patch(at,who); ref=json.load(open(F/f'{A[0]}-{n}.log'))
    for how in ('checkpoint','as the player','transcript','acts'):
        g=F/f'{A[0]}-{n}-x.json'; shutil.copy(src,g); cp=P.checkpoint_path(g); cp.unlink(missing_ok=True)
        if how=='checkpoint': shutil.copy(P.checkpoint_path(src),cp)
        try:
            if how in('checkpoint','as the player'): w,r=P.load_report(g,ship_factory); said=r.how+' | '+' '.join(r.words if isinstance(r.words,(list,tuple)) else [str(r.words)])
            else: w=P.replay(P.load_file(g),ship_factory,road=P.BY_TRANSCRIPT if how=='transcript' else P.BY_ACTS); said=''
        except Exception as e: print('#',n,how,'NOT OPENED',type(e).__name__,str(e)[:420]); continue
        print('#',n,how,said[:520]); s=st(w); print('    ',s)
        try: w.run(3600); l=[(e.tick,e.kind,e.text) for e in w.first_hull.log]; d=next((i for i,(a,b) in enumerate(zip(l,map(tuple,ref))) if a!=b),None); print('     an hour on: tick',w.clock.tick,'gone',gone(w.first_hull),dig(w),'same log as the maker' if l==[tuple(x) for x in ref] else f'parts at {d}: {l[d][:3] if d is not None else (len(l),len(ref))} vs {ref[d][:3] if d is not None else None}'[:260])
        except Exception as e: print('     STOPPED',type(e).__name__,str(e)[:300])
if M=='long':
    n=A[0]; at,who=SINK['bell']; patch(at,who); w=hove_to_world()
    u={'bell':'eight bells','ev':'the land is in sight','two':'two bells','glass':'a glass'}[n]; h=seat(w,AG.OFFICER,[sb(u)],secs=36000); w.run(20000); tr=h.transcript; print(n,'replies at',[t.get('tick') for t in tr],'released',h.agent.released,'why',getattr(h.agent,'reason','') ); [print('    ',e.tick,e.kind,e.text[:170]) for e in w.first_hull.log if 'agent' in e.kind or 'bell' in e.kind][-1:]
if M=='harpy': # a model in another ship, kept with her boat away
    patch(900,'X'); w=hove_to_world(); w.world_order('ship: a brig-sloop "X" of Britain at 49 30.3 N 5 29.8 W, bound for Falmouth, intent: bound for Falmouth','t'); w.run(60); c=w.vessels.find('X').crew; print('crewed',c is not None)
    h=seat(c,AG.OFFICER,[sb('eight bells')],secs=36000); c.submit('go to the boat'); w.run(10000); print('replies at',[t.get('tick') for t in h.transcript],'released',h.agent.released,'X gone',gone(c),'f',c.ship.extra.get('foundered')); [print('    ',e.tick,e.kind,e.text[:150]) for e in c.log if e.tick>880 and e.kind.startswith(('agent','clock','ship','crew','watch'))]
if M=='until':
    for n in ('ashore','aboard','off'):
        at,who=SINK[n]; W=World._second; patch(at,who); g=F/f'{A[0]}-{n}-u.json'; shutil.copy(F/f'{A[0]}-{n}.json',g); P.checkpoint_path(g).unlink(missing_ok=True); w,r=P.load_report(g,ship_factory,until_tick=at+200); print('#',n,'until',at+200,r.how,' '.join(r.words)[:330]); print('    ',st(w)); q(w,'the ship','set the jib'); w.run(900); f=F/'u2.json'; P.save_to_file(w,f); a=dig(w); 
        for h in(0,1):
            if h: P.checkpoint_path(f).unlink()
            x,r=P.load_report(f,ship_factory); print('       saved again',r.how,dig(x)==a)
        World._second=W
if M=='door':
    at,who=SINK['bell']; patch(at,who); w=hove_to_world(); 
    if A[0]=='leave': h=seat(w,AG.OFFICER,[sb('a glass'),sb('a glass'),sb('a glass'),reply('enough',call('opt_out',reason='she is lost'))],secs=36000)
    else:
        from freesail.agents.fake import Reply
        h=seat(w,AG.OFFICER,[reply('',call('submit_order',text='say well')),sb('a glass')],secs=36000); h.budget_tokens=int(A[1])
    w.run(16000); print(A[0],'replies',[t.get('tick') for t in h.transcript],'released',h.agent.released); [print('    ',e.tick,e.kind,e.text[:190]) for e in w.first_hull.log if e.kind.startswith('agent') and ('stood_by' not in e.kind and 'resumed' not in e.kind)]
if M=='day':
    from freesail.core.world import Scenario; from freesail.combat.guns import battery_of
    w=make_world(int(A[0]),'data/ships/frigate-36.yaml',Scenario(start_time=datetime(1805,6,12,10,0),position={'lat_deg':49.7,'lon_deg':-5.3},region='channel-west',ports=['falmouth'],wind_from_deg=250,wind_speed_kn=14,crewed={'cap':3}))
    w.run(60); lg=lambda:[w.first_hull.log.digest()[:12]]+[ (v.name,v.crew.log.digest()[:8]) for v in w.vessels.vessels if v.crew is not None]
    for o in ('ship: a brig-sloop "Harpy" of Britain at 49 41.5 N 5 18 W, bound for Falmouth, intent: cruise off the Lizard within 20 miles','ship: a privateer schooner "Renard" of France at 49 44 N 5 22 W, bound for Brest, intent: cruise for prizes off the Lizard within 20 miles','captain: cruise for prizes off the Lizard within 20 miles'): print(w.world_order(o,'t').text[:80])
    for k in range(26): 
        w.run(3600)
        if k==3: w.submit('go to the boat'); 
        if k in(3,): w.run(600); w.submit('come alongside')
        if k%5==0: print(k,w.clock.tick,lg(),len(w.first_hull.log),battery_of(w.first_hull.ship).rounds_fired)
    print('end',lg(),round(w.position.lat_deg,7),round(w.position.lon_deg,7))
if M=='bilge': # lost on the ground: her work goes on as the trunk's
    whole=World._second
    def f(self):
        whole(self)
        if self.is_followed and self.clock.tick==400: self.ship.extra['aground']=True; self.water._founder(WaterState(),400)
    World._second=f; w=hove_to_world(); w.run(8000); print('bilged',w.first_hull.log.digest()[:12],len(w.first_hull.log),gone(w.first_hull),w.submit('the ship').text[:90])
if M=='default':
    at,who=SINK['bell']; patch(at,who); w=hove_to_world()
    for nm in A:
        st=AG.STATION_FACTORIES[nm](world=w); h=Harness(w,st,Fake([sb('eight bells')],loop=True)); h.model_name,h.door='the fake','runner'; h.start(); print(nm,str(st.policy)[:160])
    w.run(16000)
    for k,h in w.first_hull.agents.items(): print('   ',k,[t.get('tick') for t in h.transcript],'released',h.agent.released)
if M=='kinds':
    for nm in (AG.OFFICER,'captain'):
        for lab,script in (('stands by until eight bells',[sb('eight bells')]),('says all well, never stands by',[reply('',call('submit_order',text='say all well'))]),('writes a note, never stands by',[reply('',call('journal',note='All well.'))]),('a word of prose alone',[reply('Nothing to do.')]),('stands by until a sail sighted',[sb('a sail sighted')])):
            for pol in ('own','600'):
                W=World._second; patch(300 if A[0]=='sunk' else 0,'first'); w=hove_to_world(); scr=[lambda last,_t,one=script[0]: reply('') if 'tool_results' in last else one]; st_=AG.STATION_FACTORIES[nm](**({} if pol=='own' else {'policy':SamplingPolicy.in_lockstep(600)}),world=w); h=Harness(w,st_,Fake(scr,loop=True)); h.model_name,h.door='the fake','runner'; h.start(); w.run(16000); t=sorted({x.get('tick') for x in h.transcript}); print(f'{nm[:8]:8} {pol:4} {lab:42} asked {len(t):3}: {t[:4]} .. {t[-3:]}', 'paused' if getattr(h.agent,'paused',None) else '', [e.text[-90:] for e in w.first_hull.log if 'pause' in e.kind][:1]); World._second=W

if M=='anchor': # afloat at anchor across turns, a consort at anchor by, her boat out and home, her cable veered
    w=at_anchor_in(CARRICK_ROAD); print(w.world_order('ship: a brig-sloop "Harpy" of Britain at 50 9.3 N 5 2.3 W, lying at anchor','t').text[:120]); w.run(1200); w.submit('send the boat ashore'); w.run(16*3600); w.submit('veer cable to 100 fathoms'); w.run(12*3600)
    print('log',w.first_hull.log.digest(),len(w.first_hull.log),[ (v.name,v.crew.log.digest()[:10]) for v in w.vessels.vessels if v.crew is not None],round(w.position.lat_deg,8),round(float(w.ship.heading),8)); [print('   ',e.tick,e.text[:110]) for e in w.first_hull.log if 'ebb' in e.text or 'flood' in e.text or 'swing' in e.text][:6]
if M=='cross':
    patch(1200,'first')
    for v in ('f0','f4'):
        w,r=P.load_report(F/f'{v}-tide.json',ship_factory); t=w.clock.tick; w.run(46000-t); print(v,r.how,'from',t,'to',w.clock.tick,'hers after the load',[(e.tick,e.text[:60]) for e in w.first_hull.log if e.tick>t])
