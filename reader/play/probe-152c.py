"""Reads and prints. Package 152 at fd9e24e28: DECK (another officer between), CONSENT, ANOTHER (a game opened under a held call), OLD (saves of other builds). Stand-ins only."""
import sys; part,d=sys.argv[1],sys.argv[2]; sys.argv=['x','none',d]
exec(open('probe-152b.py').read())
import threading
from freesail.agents.harness import Harness
from freesail.agents.fake import Fake
from freesail.agents.model import Reply
from freesail.agents.remote import make_station
def opened(tick=1):
    t=Path(tempfile.mkdtemp()); [shutil.copy(f,t/f.name) for f in Path(d).glob('k.*')]; b=q(lambda:W(t,load(t/'k.json','checkpoint'),give=False)); b.g.driver.tick(tick) if tick else None; return b
def line(b): print('   LINE:',[e.text for e in b.g.world.log if e.kind=='agent.stationed'][-1].split('bridge): ')[-1])
def officer2(w,name='second officer'):
    x=Harness(w,make_station(w,name,None),Fake([Reply()],loop=True)); x.save_fn=lambda *_:None; x.start(); return x
def both(w):
    for n in (OFFICER,'second officer'):
        a=w.agents.get(n)
        if a: a=a.agent; print('     ',n,'| deck',a.has_deck,'| general',a.general,'|',a.leaves_said(),'| away' if a.released else '')
def sub(b,x):
    e=b.b.serve('submit_order',{'text':x}); print('   officer orders',repr(x),'->',str(e)[:330].replace('\n',' '))
if part=='DECK':
    b=opened(); w=b.g.world; x=officer2(w); say(b,'second officer, you have the deck'); both(w); b.sit(); line(b); print(' the first is back:'); both(w)
    i=b.brief.find('deck'); print('   BRIEF:',[l.strip()[:300] for l in b.brief.split('\n') if 'deck' in l and ('You have' in l or 'has the deck' in l or 'not the deck' in l or 'no deck' in l)][:4]); print('   BRIEF allows:',[l.strip()[:300] for l in b.brief.split('\n') if 'tack ship' in l][:3])
    sub(b,'tack ship'); sub(b,'set the fore topsail'); say(b,'you have the deck'); both(w); say(b,'officer, you have the deck'); both(w)
    print('== the second given the deck, then the captain takes it, then the first comes'); b=opened(); w=b.g.world; x=officer2(w); say(b,'second officer, you have the deck'); say(b,'I have the deck'); b.sit(); line(b); both(w)
    print('== the second is there without the deck'); b=opened(); w=b.g.world; x=officer2(w); b.sit(); line(b); both(w)
    print('== the captain gives the deck to an empty station'); b=opened(); say(b,'you have the deck'); say(b,'I have the deck'); say(b,'you have the deck'); b.sit(); line(b); both(b.g.world)
    print('== the readings while nobody is there'); b=opened()
    for r in ('the officer of the watch','who has the deck','the stations',"the officer's orders",'the orders given to the officer'): e=b.g.world.submit(r); print('   ',r,'->',e.text[:400])
    say(b,'you may not tack ship'); e=b.g.world.submit('the officer of the watch'); print('   after ->',e.text[:400])
elif part=='CONSENT':
    def rec(t,**k): 
        for o in (t/'consent').glob('*'):
            if 'second-door' in o.name: o.unlink()
        if k: consent.Record(MODEL,'t',**({'date':'2026-12-31','verdict':consent.YES,'answer':'Yes, still.','drill':'passed'}|k)).write(t/'consent')
    def drill(b):
        for n,a in (('library',{'topic':'primer 6','section':'watches'}),('journal',{'note':'The drill: a line.'}),('stand_by',{'until':'eight bells'})): r=b.b.serve(n,a)
        return r
    def phase(b): return b.b.phase,b.g.driver.desk.seat_at(OFFICER).phase if b.g.driver.desk.seat_at(OFFICER) else None
    b=opened(); rec(b.t); b.sit(); print('record gone:',phase(b)); b.b.serve('answer',{'text':'Yes.'}); drill(b); print('   yes and the drill:',phase(b),b.held()); line(b)
    b=opened(); rec(b.t); b.sit(); b.b.serve('answer',{'text':'Yes.'}); b.end('itself'); print('record gone, yes, the session dies before the drill:',b.held(),'held over',b.h.agent.held_over); b.sit(); print('   the next session:',phase(b)); drill(b); print('   ',phase(b),b.held()); line(b)
    b=opened(); rec(b.t); b.sit(); b.b.serve('answer',{'text':'Yes.'}); drill(b); b.end('close'); p=b.save('z'); c=q(lambda:W(b.t,load(p,'checkpoint'),give=False)); rr=c.sit(); print('asked afresh, seated with nothing, closed and opened once more:',c.held()); line(c)
    b=opened(); rec(b.t); b.sit(); b.b.serve('answer',{'text':'No, thank you.'}); b.end('itself'); print('record gone, and a no:',b.held()['released'],'held over still',b.h.agent.held_over); say(b,'I have the deck'); b.sit(); print('   next session:',phase(b),b.held())
    b=opened(); rec(b.t,answer='Yes, but ask me about a fight first.'); b.sit(); print('another yes on record since (asked again somewhere else):',phase(b),b.held()); line(b)
    b=opened(); rec(b.t,drill=''); b.sit(); print('another yes with no drill:',phase(b)); drill(b); print('   ',phase(b),b.held()); line(b)
    b=opened(); rec(b.t,verdict=consent.CONDITIONAL); b.sit(); print('a conditional word on record since:',phase(b),b.held()['released'])
elif part=='ANOTHER':
    from test_mcp_server import frigate_world
    t=Path(tempfile.mkdtemp()); yes(t,MODEL); g=Game(t); c=GameClient('http://localhost:8000','officer',http=g.http); b=M.Bridge(c,MODEL,wait=60.0,tell_owner=lambda x:print('   BRIDGE TELLS THE OWNER',x[:200])); read_whole(b,b.serve('get_brief',{}))
    for x in GIVE: g.world.submit(x)
    def held(name,args,act):
        got={}; th=threading.Thread(target=lambda:got.update(x=b.serve(name,args)),daemon=True); th.start(); e=time.monotonic()+20
        while not getattr(b,'_in_wait',True) and time.monotonic()<e: time.sleep(.01)
        time.sleep(1); t0=time.monotonic(); r=act(); th.join(75); print('   the held call ended after %.1f s'%(time.monotonic()-t0)); return got.get('x','NOT ENDED'),r
    w1=g.world; h1=w1.agents[OFFICER]
    def start(**k): r=g.http.post('/api/harbour/start',json=k); print('   start ->',r.status_code,str(r.json())[:330]); return r
    n0=len(w1.log); dig=w1.log.digest()
    print('== a new game from the page, a stand-by held'); said,_=held('stand_by',{'until':'eight bells'},lambda:start(scenario='data/scenarios/encounter.yaml',lose_unsaved=True))
    print('   TOLD:',said[:700].replace('\n',' ')); w2=g.driver.world; print('   the first game: lines since',[e.text[:160] for e in list(w1.log)[n0:]],'officer released',h1.agent.released,h1.agent.released_reason)
    print('   another game now',w2 is not w1,'| its agents',list(w2.agents),'| its officer holds',(w2.agents[OFFICER].agent.has_deck,w2.agents[OFFICER].agent.leaves_said()) if OFFICER in w2.agents else None); print('   new log, of the officer:',[e.text[:150] for e in w2.log if e.kind.startswith('agent.')]); print('   owner told',[x[:170] for x in g.said[-4:]])
    j=len(h1.journal.entries); d1=w1.log.digest(); print('   a note:',b.serve('journal',{'note':'Here in the second.'})[:200]); print('   old journal and log untouched',len(h1.journal.entries)==j and w1.log.digest()==d1,'| in the new',[x.text for x in w2.agents[OFFICER].journal.entries][-1:] if OFFICER in w2.agents else None)
    print('   saves',sorted(p.name for p in (t/'saves').glob('*')) if (t/'saves').exists() else None)
    print('== the game ended at the harbour, a stand-by held, and then another'); g.driver.tick(5); said,_=held('stand_by',{'until':'eight bells'},lambda:print('   end ->',g.http.post('/api/harbour/end',json={'lose_unsaved':True}).json().get('lines'))); print('   TOLD:',said[:600].replace('\n',' ')); print('   phase',b.phase,'| saves',sorted(p.name for p in (t/'saves').glob('*')) if (t/'saves').exists() else None,'| second game officer released',w2.agents[OFFICER].agent.released if OFFICER in w2.agents else None)
    start(scenario='data/scenarios/squadron.yaml'); print('   next call:',b.serve('readings',{})[:400].replace('\n',' '),'| agents',list(g.driver.world.agents))
elif part=='OLD':
    for n in sys.argv[2:] : pass
    for road in ('checkpoint','replay'):
        try: b=q(lambda:W(None,load(Path(d)/'k.json',road),give=False)); a=b.h.agent; print(road,b.g.world.log.digest()[:16],'released',a.released,'held over',getattr(a,'held_over',None)); say(b,'you may not tack ship'); say(b,'I have the deck'); b.sit(); print('   ',b.held()); line(b)
        except Exception as e: import traceback; print(road,'FAILS',type(e).__name__,str(e)[:300]); print('   ',traceback.format_exc().strip().split('\n')[-3][:200])
