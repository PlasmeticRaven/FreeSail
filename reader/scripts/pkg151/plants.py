import os,subprocess,sys
S=os.environ['S']; T=S+'/pp'
P=[("things go by post alone","freesail/world/people.py","return any(_keeps(t, p) for p in going)","return any(t.keeper == p.id for p in going)"),
("...and nobody else asked","freesail/world/people.py","if any(_keeps(t, p) for p in others):","if False:"),
("both of these","freesail/world/people.py",None,None),
("the whole company goes","freesail/world/people.py","or (not getattr(p, \"dead\", False) and str(p.hull or \"\") != hull_id)","or False"),
("everybody stays","freesail/world/people.py","str(p.hull or \"\") != hull_id)","True)"),
("the list by post","freesail/world/people.py","if _keeps(t, p)]\n        if not kept","if t.keeper == p.id]\n        if not kept"),
("People.remove by post","freesail/world/people.py","if _keeps(t, person):  # his, by","if t.keeper == person.id:  # his, by"),
("her name not kept","freesail/world/people.py","if self.registry.by_home.get(self.hull_id):","if False:"),
("reach by post","freesail/world/things.py","if _keeps(thing, person):  # his by","if thing.keeper == person.id:  # his by"),
("take by post","freesail/orders/free.py","if TH._keeps(thing, person):","if thing.keeper == person.id:"),
("pick names every ship's","freesail/orders/free.py","hers = [t for t in found if TH.of_this_ship(world, t)]","hers = found"),
("fetch: her people first","freesail/orders/port.py","p = her_people.find_of(who, sender) if hasattr(her_people, \"find_of\") else None","p = None"),
("every captain the player's","freesail/world/orders.py","and _players_own(world):","and True:"),
("find_of: the dead too","freesail/world/people.py","if str(p.home or \"\") == str(home_id) and not getattr(p, \"dead\", False)","if str(p.home or \"\") == str(home_id)"),
]
for name,f,a,b in P:
    subprocess.run(['git','-C',T,'checkout','-q','.'],check=True); p=f'{T}/{f}'; s=open(p).read()
    pairs=[(a,b)] if a else [(x[2],x[3]) for x in P[:2]]
    for a,b in pairs: assert s.count(a)==1,(name,s.count(a)); s=s.replace(a,b)
    open(p,'w').write(s)
    r=subprocess.run([S+'/venv/bin/python','-m','pytest','-q','--slow','-p','no:cacheprovider','-n','2','tests/test_known_by_their_ship.py'],cwd=T,capture_output=True,text=True,timeout=280)
    F=[l.split('::')[1].split(' - ')[0][:60] for l in r.stdout.splitlines() if l.startswith('FAILED')]; print(f'{name:28s}', 'CAUGHT by '+str(len(F))+': '+'; '.join(F)[:170] if F else 'NOT CAUGHT  '+r.stdout.strip().splitlines()[-1][:60],flush=True)
