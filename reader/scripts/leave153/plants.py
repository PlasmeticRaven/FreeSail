import os,subprocess
S=os.environ['S']; T=S+'/lp2/'
L='freesail/world/leave.py'; R='freesail/world/reports.py'; O='freesail/orders/stations.py'
P=[("a yes of any words","freesail/world/reports.py","or not leave.is_plain_yes(words):",":"),
("a 'no' or a wait in his asking let by",L,"    if barred(words):\n        return \"\"\n    read, found","    read, found"),
("two orders named, the first taken",L,"return found[0] if len(set(found)) == 1 else \"\"","return found[0] if found else \"\""),
("any talk before it",R,"if not mine or data.get(\"speaker\") != mine or data.get(\"station\") != \"captain\":","if not mine:"),
("the yes not spent","freesail/core/world.py","leave_used(self, actor, text)","pass"),
("accents not folded",L,"    if text.isascii():\n        return text","    return text"),
("'him' is anybody",L,"        return False  # of an older save","        return True  # of an older save"),
("deck given to a sick officer",R,"        person.sick\n        or not","        not"),
("deck given to a sleeping one",R,"        or knowledge.is_asleep(world, person)\n",""),
("wounded not asked",  "freesail/crew/health.py","body is not None and body.hurt in (\"wounded\", \"sick\")","body is not None"),
("the log's tail of the gunroom",  "freesail/world/movement.py","if from_the_deck and PLACES[place_id].below","if PLACES[place_id].below"),
("'say to' read as leave",O,"return None if _SAID.match(deck) else _ALLOW.match(deck)","return _ALLOW.match(deck)"),
("question of the thing ('can be set?')",L,"r\" (?:can|may|are to|is to|had better) (?:now )?be (?P<done>\"","r\" (?:can|cannot|may|are to|is to|had better) (?:now )?be (?P<done>\"")]
for n,f,a,b in P:
    subprocess.run(['git','-C',T,'checkout','-q','.'],check=True); s=open(T+f).read(); assert s.count(a)==1,(n,s.count(a)); open(T+f,'w').write(s.replace(a,b))
    r=subprocess.run([S+'/venv/bin/python','-m','pytest','-q','-p','no:cacheprovider','-n','4','tests/test_captains_leave_153.py'],cwd=T,capture_output=True,text=True,timeout=300)
    F=[l.split('::')[1].split(' - ')[0][:70] for l in r.stdout.splitlines() if l.startswith('FAILED')]; print(f'{n:42s}',f'caught by {len(F)}: {F[0]}' if F else 'NOT CAUGHT',flush=True)
