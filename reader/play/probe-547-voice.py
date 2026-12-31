src=open('probe-547-roads.py').read().split("print('== A")[0]; exec(src)
t=Path(tempfile.mkdtemp()); g=Game(t); _granted(g,WEIGHTS); w=g.world
w.world_order('person: supercargo "Mr Pentreath" aboard in the cabin'); w.world_order(f'seat: {WEIGHTS} as Mr Pentreath for 6 samples')
V=next(iter(director_seats(w))); u=lambda w:(seats.used_words(w,V,director_seats(w)[V]) if V in director_seats(w) else 'NO SEAT')
a=_door(g,'Mr Pentreath',WEIGHTS); k=a['key']
def s(g,k,n):
    for _ in range(n):
        if g.world.agents['mr pentreath'].agent.released: return
        _reply(g,'Mr Pentreath',k,'',('stand_by',{'until':'ten minutes'})); g.driver.tick(600)
s(g,k,2); print(V,'before',u(w)); r=g.http.post('/api/agents/Mr Pentreath/release',json={'reason':'x','key':k}); print(r.status_code); b=_door(g,'Mr Pentreath',WEIGHTS); print('again',b['words'][-90:],u(w),adm(w))
p=t/'v.json'; replay.save_to_file(w,p); c,_=replay.load_report(p,ship_factory); g2=Game(t,world=c); g2.world.consent_records_dir=g.records; b=_door(g2,'Mr Pentreath',WEIGHTS); print('save',b['words'][-90:],u(c),adm(c)); s(g2,b['key'],9); print('end',u(c),c.agents['mr pentreath'].agent.samples)
