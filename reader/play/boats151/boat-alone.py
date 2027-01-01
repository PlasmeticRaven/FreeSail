"""The owner's first check: the captain is in his launch when his ship founders. Can he command her, come alongside another ship, land at a quay; is everybody counted once after each step; a save in the middle of each by three roads. boat-alone.py K DIR WHAT"""
import sys,json,pathlib; K_=sys.argv[1]; exec(open(K_+'/scene.py').read()); O=pathlib.Path(sys.argv[2]); O.mkdir(exist_ok=True,parents=True); WHAT=sys.argv[3]
def census(w,tag=''):
    men={}
    for h in w.hulls.values():
        c=(getattr(h.ship,'extra',{}) or {}).get('crew'); s=list(getattr(c,'sailors',()) or ())
        if s: bk={}; [bk.__setitem__(getattr(x,'books','') or 'own',bk.get(getattr(x,'books','') or 'own',0)+1) for x in s]; men[h.id]=(len(s),bk)
        b=h.dealings.boat if getattr(h,'dealings',None) else None
        if b is not None and (b.hands or b.loads): men[h.id+' boat']=len(b.hands)+sum(len(x[0]) for x in b.loads)
    P=[p for p in w.registry.persons()]; where={}
    for p in P:
        k=('dead ' if getattr(p,'dead',False) else '')+(str(p.hull) if p.hull else f'nowhere:{p.where}' if not p.port else f'ashore:{p.port}'); where.setdefault(k,[]).append(p.name)
    ids=[(p.id,p.home) for p in P]; print(f'   [{w.clock.tick}] {tag}: hulls {list(w.hulls)} | men {men} | named {len(P)} (twice listed {len(ids)-len(set(ids))})',{k:(len(v) if len(v)>6 else v) for k,v in where.items()})
def me(w): return knowledge.players_person(w)
def bowen(w): return next(p for p in w.registry.persons() if p.name=='Captain Bowen')
def at(w): p=bowen(w); m=me(w); return f'{p.name} (the player\'s person is {m.name if m else None}): hull {p.hull}, home {p.home}, {p.where}, port {p.port}; the drivers follow {w.followed}; the player\'s ship {w.players.id}'
def both(w): return [(h.id,[(e.tick,e.kind,e.text) for e in h.log]) for h in w.hulls.values()]
def save(w,name,more=600):
    f=O/(name+'.json'); replay.save_and_say(w,f); a=(at(w),w.clock.tick); w2=replay.trial_copy(w,raising=True); w2.run(more); end=(at(w2),both(w2))
    for road in ('checkpoint','transcript','acts'):
        try:
            if road=='checkpoint': c,r=replay.load_report(f,ship_factory); how=r.how
            else: c=replay.replay(json.loads(f.read_text()),ship_factory,road=dict(transcript=replay.BY_TRANSCRIPT,acts=replay.BY_ACTS)[road]); how=road
        except Exception as z: print('     SAVE',name,road,'REFUSED',type(z).__name__,str(z)[:300]); continue
        s=(at(c),c.clock.tick)==a; c.run(more); q=both(c); print('     SAVE',name,how,'same at the save',s,'| same place at the end',at(c)==end[0],'| every log the same',q==end[1],'' if s else (at(c),a),flush=True)
def news(w,t,n=14):
    for h in w.hulls.values():
        for e in [e for e in h.log if e.tick>=t and e.kind.startswith(('boat','person','company','ship.found','ship.aground','ship.afloat','ground','prize','action'))][-n:]: print('     ',h.id,e.tick,e.severity.name,e.kind,'|',e.text[:330])
def adrift():
    """He takes command of the Juno, goes down into her launch with a lieutenant's leave, and she founders."""
    w,j=scene(company=False,alone=True); census(w,"start"); print(W(w,f'command: a new command for {me(w).name}: the frigate "Juno" at Torbay').text[:200])
    say(w,'go to the launch'); say(w,'come alongside the Juno')
    for k in range(40):
        w.run(60)
        if str(me(w).hull)=='juno': break
    say(w,'take command of her'); w.run(60); print('  ',at(w)); census(w,'in command of the Juno')
    for k in range(900): e=w.world_order('aboard: a seam found working',source=knowledge.OWNER_SOURCE)
    print(e.text[:100]); say(w,'go to the launch'); say(w,'give way'); say(w,'steer east'); w.run(60); census(w,'in her launch'); say(w,'the people'); w.run(300); say(w,'lie on your oars')
    for k in range(60):
        if 'juno' not in w.hulls or w.hulls['juno'].ship.extra.get('foundered'): break
        w.run(60)
    t=w.clock.tick-60; print('the Juno gone from the world','juno' not in w.hulls,'tick',w.clock.tick); w.run(60); return w,j,t
if __name__=='__main__':
    w,j,t=adrift(); news(w,t); census(w,'ship gone'); print('  ',at(w)); [say(w,o) for o in ('where am I','the people','the boat','come alongside','pull for the ship','come aboard','recall the boat','go to the cabin')]
    if WHAT!='look': save(w,'ship-gone')
    if WHAT in('board','all','look'):
        c=replay.trial_copy(w,raising=True); print('== another ship'); t=c.clock.tick; [say(c,o) for o in ('give way','come alongside the Amazon')]; c.run(120); WHAT!='look' and save(c,'pulling-for-the-amazon'); 
        for k in range(60):
            c.run(60)
            if str(bowen(c).hull)=='the ship': break
        c.run(60); news(c,t); census(c,'aboard the Amazon?'); print('  ',at(c)); [say(c,o) for o in ('where am I','the people','set the topsails','go to the boat','take command of her')]; WHAT!='look' and save(c,'aboard-the-amazon')
        c.run(3600); census(c,'an hour on'); say(c,'the people')
    if WHAT in('quay','all','look'):
        c=replay.trial_copy(w,raising=True); print('== the quay'); t=c.clock.tick; [say(c,o) for o in ('give way','pull for the quay')]; c.run(300); WHAT!='look' and save(c,'pulling-for-the-quay')
        for k in range(90):
            c.run(60); mk=getattr(c.own.ship.extra.get('oars') if hasattr(c.own.ship,'extra') else None,'pulling_for',None) or {}
            if mk.get('landed'): break
        c.run(60); news(c,t); census(c,'landed'); print('  ',at(c)); [say(c,o) for o in ('where am I','go ashore')]; c.run(300); census(c,'ashore?'); print('  ',at(c)); WHAT!='look' and save(c,'landed'); [say(c,o) for o in ('where am I','go to the boat','give way','steer south')]; c.run(900); print('  ',at(c)); news(c,c.clock.tick-1500); census(c,'off again')
