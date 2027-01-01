"""Reads and prints. A save of the officer seated, opened at the harbour while that officer's call is held: the deck. Argument: what the call is."""
import sys; part0=sys.argv[1]; sys.argv=['x','none','x']
exec(open('probe-152b.py').read())
import threading
for save_when in ('before the stand-by','while standing by'):
    t=Path(tempfile.mkdtemp()); yes(t,MODEL); g=Game(t); c=GameClient('http://localhost:8000','officer',http=g.http); b=M.Bridge(c,MODEL,wait=60.0 if part0=='held' else 0.0,tell_owner=lambda x:None); read_whole(b,b.serve('get_brief',{}))
    for x in GIVE: g.world.submit(x)
    (t/'saves').mkdir(exist_ok=True); p=t/'saves'/'mine.json'
    def sv():
        with g.driver.lock: replay.save_to_file(g.world,p)
    if save_when.startswith('before'): sv()
    got={}; th=threading.Thread(target=lambda:got.update(x=b.serve('stand_by',{'until':'eight bells'})),daemon=True); th.start(); time.sleep(3)
    if not save_when.startswith('before'): sv()
    r=g.http.post('/api/harbour/start',json={'load':str(p),'lose_unsaved':True}); w=g.driver.world; print('==',save_when,r.status_code,'opened',state(w.agents[OFFICER])); n=len(w.log); th.join(75); time.sleep(.5)
    if 'x' in got: r=read_whole(b,got['x'])
    if part0!='held': b.serve('readings',{})
    print('   then',state(w.agents[OFFICER]),'| lines',[e.kind+': '+e.text[:400] for e in list(w.log)[n:]]); i=r.find('deck') if isinstance(r,str) else -1
    if isinstance(r,str): print('   brief says deck:',[l.strip()[:200] for l in r.split('\n') if 'You have the deck, since' in l or 'You have not the deck' in l][:3])
