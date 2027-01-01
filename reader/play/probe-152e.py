"""Reads and prints. EMPTY: what a chat client's model meets once the harbour has ended the game. LOAD: the player's own save, made with the officer seated, opened at the harbour under the seated model."""
import sys; part0=sys.argv[1]; sys.argv=['x','none','x']
exec(open('probe-152b.py').read())
def game(road='chat',standby=True):
    t=Path(tempfile.mkdtemp()); yes(t,MODEL); g=Game(t); c=GameClient('http://localhost:8000','officer',http=g.http); b=M.Bridge(c,MODEL,wait=0.0,tell_owner=lambda x:print('   OWNER(bridge):',x[:230])); read_whole(b,b.serve('get_brief',{}))
    for x in GIVE: g.world.submit(x)
    if standby: b.serve('stand_by',{'until':'eight bells'})
    return t,g,b
def call(b,n,a={}):
    r=b.serve(n,a); r=read_whole(b,r) if 'Part 1 of' in r else r; print('   >',n,a,'->',r[:520].replace('\n',' ')); return r
if part0=='EMPTY':
    t,g,b=game(); w1=g.world; print('End:',g.http.post('/api/harbour/end',json={'lose_unsaved':True}).json()['lines'],'started',g.http.app.state.harbour.started)
    r=call(b,'readings'); w=g.driver.world; print('   a ship in this world:',getattr(getattr(w,'ship',None),'name',None),type(w.ship).__name__,'| position',getattr(w,'position',None),'| stations',{n:h.agent.released for n,h in w.agents.items()},'| its log',[e.text[:200] for e in w.log]); print('   server said',[x[:200] for x in g.said[-2:]])
    i=r.find('The ship'); print('   OF THE SHIP:',r[i:i+500].replace('\n',' ')); print('   RULES:',[l[:200] for l in r.split('\n') if 'captain' in l.lower()][:3])
    call(b,'state'); call(b,'stand_by',{'until':'eight bells'}); print('   harbour page state:',str(g.http.get('/api/harbour/state').json().get('game'))[:300])
    print('-- a program that asks for the first time, no game in play'); c=GameClient('http://localhost:8000','officer',http=g.http); yes(t,OTHER_MODEL); b2=M.Bridge(GameClient('http://localhost:8000','watcher',http=g.http),OTHER_MODEL,wait=0.0,tell_owner=lambda x:None); call(b2,'get_brief'); print('   ',b2.phase,list(g.driver.world.agents))
    print('-- the next game'); r=g.http.post('/api/harbour/start',json={'scenario':'data/scenarios/squadron.yaml'}); print('  ',r.status_code,str(r.json().get('lines',r.json()))[:120]); call(b,'readings'); print('   aboard',list(g.driver.world.agents),b.phase)
else:
    for sb in (False,True):
        t,g,b=game(standby=sb); print('== standing by' if sb else '== not standing by','| held',state(g.world.agents[OFFICER]) ); (t/'saves').mkdir(exist_ok=True); p=t/'saves'/'mine.json'
        with g.driver.lock: replay.save_to_file(g.world,p)
        r=g.http.post('/api/harbour/start',json={'load':str(p),'lose_unsaved':True}); print('  ',r.status_code); w=g.driver.world; n=len(w.log); h=w.agents[OFFICER]; print('   opened: released',h.agent.released,state(h)); call(b,'readings'); h=w.agents[OFFICER]; print('   after its next call',state(h),'| lines',[e.text[:330] for e in list(w.log)[n:]])
