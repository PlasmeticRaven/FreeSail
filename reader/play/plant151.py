import sys,subprocess,os
S="/tmp/claude-0/s/268865888708/scratchpad"; T=S+"/pl"; os.chdir(T)
P="freesail/world/people.py"; O="freesail/world/orders.py"; PO="freesail/orders/port.py"; B="freesail/orders/boat.py"; D="freesail/world/dealings.py"; ST="freesail/orders/stations.py"
L="tests/test_boat_sent_by_the_lookouts_words.py"; R="tests/test_parted_from_her_own.py"; M="tests/test_director_moves_a_person_aboard.py"
plants=[
("514 two sails refused",PO,"        known = _one_sail_meant(world, name)\n","        known = None\n",L),
("514 her distance picks",PO,"        if nearest < next_one / 2.0:","        if False:",L),
("514 where she lies",D,"        lies = _lies(world, target, her)","        lies = ''",L),
("514 recall wired",B,'and errand.errand == "to_ship":','and False:',L),
("514 recall: her two stages off the list",D,"        self.jobs = [j for j in self.jobs if not any(j is m for m in mine)]\n","",L),
("514 recall: nobody landed",D,"        state.landing = state.landing_of = ()\n        state.fetching","        state.fetching",L),
("514 recall: refused once alongside",D,'        if not any(j.payload.get("stage") == "alongside" for j in mine):','        if False:',L),
("514 hail of her boat",ST,"            raise OrderError(_hail_of_her_boat(world, words) or HAIL_NAMES_NO_SAIL)\n        station","            raise OrderError(HAIL_NAMES_NO_SAIL)\n        station",L),
("530 never told",P,"            lines.extend(self._parted_from_her_own())","            pass",R),
("530 told every minute",P,"            if other in told:\n                continue\n            told.add(other)","            told.add(other)",R),
("530 never again",P,"                told.discard(other)\n                continue","                continue",R),
("530 prisoners counted",P,'if getattr(p, "dead", False) or getattr(p, "confined_to", None):\n                continue\n            away','if False:\n                continue\n            away',R),
("530 a prize's people counted",P,'if prizes.is_prize(getattr(hull, "vessel", None)):\n                continue\n            metres','if False:\n                continue\n            metres',R),
("S-A the form is not read",O,'    if m.groupdict().get("within"):\n','    if False:\n',M),
("S-A the captain moved",P,"        if p is self.captain:\n            raise OrderError(\n                f\"{p.name} commands her and goes","        if False:\n            raise OrderError(\n                f\"{p.name} commands her and goes",M),
("S-A the confined moved",P,'        if getattr(p, "confined_to", None):\n            raise OrderError(\n                f"{p.name} is {self._state_words(p)}: a prisoner','        if False:\n            raise OrderError(\n                f"{p.name} is {self._state_words(p)}: a prisoner',M),
("S-A the sick moved",P,'        if p.sick:\n            raise OrderError(f"{p.name} is sick in the sick berth; the surgeon has him.")\n        if p.occupied:\n            raise OrderError(\n                f"{p.name} is at the {p.task} and will be free at {self._when(p)}; "\n                "he is not to be called from it."\n            )\n        if p.pending is not None:\n            raise OrderError(f"{p.name} is on his way already.")\n        if p.where == place and','        if p.occupied:\n            raise OrderError(\n                f"{p.name} is at the {p.task} and will be free at {self._when(p)}; "\n                "he is not to be called from it."\n            )\n        if p.pending is not None:\n            raise OrderError(f"{p.name} is on his way already.")\n        if p.where == place and',M),
("S-A held person moved (no touch)",O,'    _touch(world, "person.move", hull=target, persons=[person])\n    try:\n        words_done','    try:\n        words_done',M),
("S-A a visitor goes about his own ship",O,'    target = hull_of(world, str(getattr(person, "hull", "") or "")) or world','    target = hull_of(world, str(getattr(person, "home", "") or "")) or world',M),
]
only=sys.argv[1:]
for name,f,a,b,t in plants:
    if only and not any(o in name for o in only): continue
    subprocess.run(["git","checkout","-q","-f"]); s=open(f).read(); n=s.count(a)
    if n<1: print("??",name,n); continue
    open(f,"w").write(s.replace(a,b,1))
    r=subprocess.run([S+"/venv/bin/python","-m","pytest","--slow","-p","no:cacheprovider","-o","addopts=","-q",t],env={**os.environ,"PYTHONPATH":T},capture_output=True,text=True,timeout=900)
    o=r.stdout.splitlines(); print(("RED  " if r.returncode==1 else "GREEN" if r.returncode==0 else "rc%d"%r.returncode),name,"(n=%d)"%n,"|",o[-1] if o else ""); [print("      ",x[:150]) for x in o if x.startswith("FAILED")]; sys.stdout.flush()
subprocess.run(["git","checkout","-q","-f"])
