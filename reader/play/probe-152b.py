"""Reads and prints. What a captain may say to take back what a closed game holds over, at an empty station, beside the same
words to the officer seated. Stand-ins only. probe-152b.py save END|CLOSE DIR ; probe-152b.py words DIR TICKS"""
exec(open('probe-388.py').read())
import time,pytest
from test_claude_door import EXIT, WAIT, Started, first_report
GIVE=('you have the deck','you may work the ship','you may tack ship','you may wear ship')
def q(f):
    import io,contextlib
    with contextlib.redirect_stdout(io.StringIO()): return f()
def real(road,d):
    t=Path(tempfile.mkdtemp()); yes(t,MODEL); mp=pytest.MonkeyPatch(); s=Started(t,mp,[first_report(),WAIT,EXIT]); assert s.start(station='officer').status_code==200 and s.admitted.wait(20)
    c=GameClient('http://localhost:8000','officer',http=s.g.http); b=M.Bridge(c,MODEL,wait=0.0,tell_owner=lambda x:None,harbour_mcp=s.launch()); read_whole(b,b.serve('get_brief',{}))
    for x in GIVE: assert s.g.world.submit(x).kind!='order.rejected'
    b.serve('stand_by',{'until':'eight bells'}); s.g.driver.tick(30); seat=s.g.driver.desk.seat_at(OFFICER)
    if 'KEPT' in road:
        s.go(); s.door().proc.wait(timeout=20); e=time.monotonic()+20
        while s.door().id in s.harbour._player_codex and time.monotonic()<e: s.harbour.tend_seats(); time.sleep(.05)
        print('kept',seat.kept_until is not None); s.g.driver.tick(60); w=s.g.world
    if road.startswith('END'): r=s.g.http.post('/api/harbour/end',json={'lose_unsaved':True}).json(); print(r.get('lines',r))
    else: s.harbour.close()
    p=Path(seat.saves[-1]); d=Path(d); d.mkdir(parents=True,exist_ok=True)
    for x in (p,p.with_suffix('.checkpoint')): shutil.copy(x,d/('k'+x.suffix))
    o=load(d/'k.json','checkpoint'); print(road,'saved',p.name,[e.text for e in o.log if e.kind=='agent.stopped'],'tick',o.clock.tick); s.close(); mp.undo()
WORDS=['I have the deck','the captain has the deck',"I'll take the deck",'you may not tack ship','officer, you may not tack ship','you may no longer wear ship','you may never tack ship','you may not work the ship',
 'tell the officer: belay that','tell the officer: do not tack','tell the officer: do not wear ship without my order','tell the officer: I withdraw my leave to wear ship','tell the officer: you have no longer my leave to tack ship',
 'tell the officer: cancel my word to tack ship','tell the officer: call me before you tack ship','tell the officer: do nothing with the ship without my order','tell the officer: you have not my general authority','tell the officer: you are not to work the ship',
 'tell the officer: I have the deck','tell the officer: you no longer have the deck','tell the officer of the watch: do not tack ship; you may wear ship','tell the officer: steer no course but mine and tack for nobody',
 'say to the officer: do not tack ship','you may not','you may not set sail','officer, belay that','you may tack ship only by day','tell the officer: you may tack ship only when I am on deck','stand down the officer of the watch','stand down the officer','stand the officer down']
def state(h):
    a=h.agent; return (bool(a.has_deck or getattr(a,'deck_held_over',False)),a.general,tuple(a.leaves_said()))
def words(d,ticks):
    for x in WORDS:
        s=q(W); q(lambda:s.g.driver.tick(30)); e0=s.g.world.submit(x); live=state(s.h) if not s.h.agent.released else (False,False,())
        t=Path(tempfile.mkdtemp()); [shutil.copy(f,t/f.name) for f in Path(d).glob('k.*')]; b=q(lambda:W(t,load(t/'k.json','checkpoint'),give=False)); 
        if ticks: b.g.driver.tick(ticks)
        e=b.g.world.submit(x); now=state(b.h); p=b.save('again'); c=q(lambda:W(t,load(p,'checkpoint'),give=False)); q(c.sit); back=(c.h.agent.has_deck,c.h.agent.general,tuple(c.h.agent.leaves_said()))
        line=[z.text for z in c.g.world.log if z.kind=='agent.stationed'][-1]; line=line[line.find('the game was closed'):]
        ok='same ' if back==live and now==back else 'DIFF '
        if e0.kind=='order.rejected' and e.kind=='order.rejected': ok='both refused '+('same ' if back==live else 'DIFF ')
        print(ok,repr(x),'| seated',live,'| back',back); print('      EMPTY SAYS:',e.kind,e.text[:330]); 
        if ok!='same ': print('      SEATED SAYS:',e0.kind,e0.text[:260])
        print('      LINE:',line[:260]); i=c.brief.find('allow'); 
if sys.argv[1]=='save': real(sys.argv[2],sys.argv[3])
elif sys.argv[1]=='words': words(sys.argv[2],int(sys.argv[3]))
