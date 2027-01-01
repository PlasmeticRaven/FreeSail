"""Reads and prints. The officer of a session the harbour started; the game closed by each road; its saves opened, and the
same model seated. Behind the tests' stand-in for the session's program. Arguments: road (end|close|server), state (live|kept)."""
exec(open('probe-388.py').read())
import signal,threading,time,os,pytest
from test_claude_door import EXIT, WAIT, Started, first_report
road,state=sys.argv[1:3]
t=Path(tempfile.mkdtemp()); yes(t,MODEL); mp=pytest.MonkeyPatch(); s=Started(t,mp,[first_report(),WAIT,EXIT])
r=s.start(station='officer'); assert r.status_code==200,r.text; assert s.admitted.wait(20)
c=GameClient('http://localhost:8000','officer',http=s.g.http); b=M.Bridge(c,MODEL,wait=0.0,tell_owner=lambda x:None,harbour_mcp=s.launch())
read_whole(b,b.serve('get_brief',{})); w=s.g.world
for x in ('you have the deck','you may work the ship','you may tack ship','you may wear ship'): assert w.submit(x).kind!='order.rejected',x
b.serve('stand_by',{'until':'eight bells'}); s.g.driver.tick(30); h=w.agents[OFFICER]; door=s.door()
def held(h): a=h.agent; return dict(deck=a.has_deck,general=a.general,leaves=a.leaves_said())
print('=====',road,state,'| held',held(h),'| harbour.started',s.harbour.started)
(t/'saves').mkdir(exist_ok=True)
own=t/'saves'/'own.json'; 
with s.g.driver.lock: replay.save_to_file(w,own)
if state=='kept':
    s.go(); door.proc.wait(timeout=20); e=time.monotonic()+20
    while door.id in s.harbour._player_codex and time.monotonic()<e: s.harbour.tend_seats(); time.sleep(.05)
    print('  session ended by itself; kept:',s.g.driver.desk.seat_at(OFFICER).kept_until is not None,held(h))
    if len(sys.argv)>3: s.g.driver.tick(int(sys.argv[3])); print('  played on',sys.argv[3],'ticks while it is kept')
n=len(w.log); m=len(s.g.said)
if road=='end':
    r=s.g.http.post('/api/harbour/end',json={}); print('  End, first asked:',r.status_code,r.json())
    if r.status_code!=200: r=s.g.http.post('/api/harbour/end',json={'lose_unsaved':True}); print('  End, said again:',r.status_code,r.json().get('lines',r.json()))
elif road=='close': s.harbour.close()
else:
    from freesail.ui.server import run_server
    threading.Timer(3,lambda:os.kill(os.getpid(),signal.SIGINT)).start()
    try: run_server(s.g.http.app,'127.0.0.1',int(os.environ.get('PORT','8765')))
    except KeyboardInterrupt: pass
    print('  the server ended on Ctrl-C')
print('  released',h.agent.released,'| let_go',repr(getattr(h.agent,'let_go',None)),'| held over',getattr(h.agent,'held_over',None),'| process gone',door.proc.poll() is not None)
for e in list(w.log)[n:]: print('  LOG',e.kind,'|',e.text)
for x in s.g.said[m:]: print('  OWNER TOLD',x[:260])
for p in sorted((t/'saves').glob('*.json')):
  for how in ('checkpoint','replay'):
    try: o=load(p,how)
    except Exception as e: print('  SAVE',p.name,how,type(e).__name__,str(e)[:200]); continue
    a=o.agents[OFFICER].agent; print('  OPENED',p.name,how,'| released',a.released,'| as saved',held(o.agents[OFFICER]))
    q=W(Path(tempfile.mkdtemp()),o,give=False); 
    if q.sit(): print('    SEATED',q.held()); print('    LOG',[e.text for e in o.log if e.kind.startswith('agent.sta')][-1])
for p in sorted((t/'saves').glob('*.json')):
    if p.stem.endswith('-r'): continue
    o=load(p,'checkpoint'); q=W(Path(tempfile.mkdtemp()),o,give=False); print('  OPENED',p.name,'the captain speaks before anyone is seated'); say(q,'I have the deck'); say(q,'you may not tack ship')
    if q.sit(): print('    SEATED',q.held())
s.close(); mp.undo()
