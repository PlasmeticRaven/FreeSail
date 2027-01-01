"""Reads and prints. TWO: two officers seated, no closing. AGAIN: asked afresh at another station. ENDS: End while a chat client's call is held. SITS DIR..: each save seated by the same model, and another."""
import sys; part=sys.argv[1]; rest=sys.argv[2:]; sys.argv=['x','none',rest[0] if rest else 'x','z']
exec(open('probe-152c.py').read().replace("part,d=sys.argv[1],sys.argv[2]","d=sys.argv[2]; part0=part").replace("sys.argv=['x','none',d]","part='none'"))
part=part0
if part=='TWO':
    b=q(W); w=b.g.world; officer2(w); say(b,'second officer, you have the deck'); both(w); say(b,'I have the deck'); both(w); sub(b,'tack ship'); sub(b,'set the fore topsail')
elif part=='AGAIN':
    b=opened(); c=GameClient('http://localhost:8000','watcher',http=b.g.http); x=M.Bridge(c,MODEL,wait=0.0,tell_owner=lambda t:None,ask_again=True); r=x.serve('state',{}); print('the same model asked again at the watcher:',x.phase); r=x.serve('answer',{'text':'Yes.'}); print('   after its yes',x.phase,sorted(p.name for p in (b.t/'consent').glob('*')))
    x.serve('opt_out',{'reason':'I would go on deck.'}); x.close(); b.sit(); print('   then at the officer station:',b.b.phase,b.held()); line(b)
elif part=='ENDS':
    for how in ('end','start','same save'):
        t=Path(tempfile.mkdtemp()); yes(t,MODEL); g=Game(t); c=GameClient('http://localhost:8000','officer',http=g.http); b=M.Bridge(c,MODEL,wait=60.0,tell_owner=lambda x:None); read_whole(b,b.serve('get_brief',{})); w1=g.world; h1=w1.agents[OFFICER]
        for x in GIVE: w1.submit(x)
        (t/'saves').mkdir(exist_ok=True); p=t/'saves'/'mine.json'
        with g.driver.lock: replay.save_to_file(w1,p)
        got={}; th=threading.Thread(target=lambda:got.update(x=b.serve('stand_by',{'until':'eight bells'})),daemon=True); th.start(); e=time.monotonic()+20
        while not getattr(b,'_in_wait',True) and time.monotonic()<e: time.sleep(.01)
        time.sleep(1.5); d1=w1.log.digest()
        if how=='end': r=g.http.post('/api/harbour/end',json={'lose_unsaved':True})
        else: r=g.http.post('/api/harbour/start',json={'scenario':'data/scenarios/encounter.yaml','lose_unsaved':True} if how=='start' else {'load':str(p),'lose_unsaved':True})
        t0=time.monotonic(); th.join(75); print('==',how,r.status_code,str(r.json().get('lines',r.json()))[:160],'| ended %.1f s after'%(time.monotonic()-t0)); said=read_whole(b,got.get('x','')) if b.phase==M.STATION else got.get('x','')
        print('   TOLD:',said[:420].replace('\n',' ')); w2=g.driver.world; print('   first log same',w1.log.digest()==d1,'| officer of it released',h1.agent.released,'| now aboard',{n:(h.agent.released,h.agent.has_deck,h.agent.leaves_said()) for n,h in w2.agents.items()},'| phase',b.phase)
        j=len(h1.journal.entries); b.wait=0.0; r=b.serve('journal',{'note':'Written after.'}); print('   a note after:',r[:160].replace('\n',' '),'| old journal grew',len(h1.journal.entries)-j,'| new',[z.text for h in w2.agents.values() for z in h.journal.entries][-1:]); r=b.serve('submit_order',{'text':'I have the deck'}); print('   an order after:',r[:160].replace('\n',' '),'| first log same',w1.log.digest()==d1)
elif part=='SITS':
    for d in rest:
        for m in (MODEL,OTHER_MODEL):
            b=opened(0); b.sit(m); print(d.split('/')[-1],'same model' if m==MODEL else 'another',b.held()); line(b)
