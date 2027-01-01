import subprocess,os,sys
S="/tmp/claude-0/s/268865888708/scratchpad"; T=S+"/pl"; os.chdir(T)
L="freesail/world/lookout.py"; G="freesail/orders/gunnery.py"; F="freesail/orders/fight.py"
P=[("the ship engaged is asked about",L,"        if engaged and any(str(i[\"id\"]) == str(engaged) for i in answer):","        if False:"),
("one of ours alone is taken",L,"            elif len(others) > 1 or self._of_our_side(world, answer[0]):","            elif len(others) > 1:"),
("a neutral the nearer is given",L,"            elif len(others) > 1 or self._of_our_side(world, answer[0]):","            elif self._of_our_side(world, answer[0]):"),
("a line of a minute ago forgotten",L,"        elif answer and (were := self._were_said(words, world)):","        elif False and (were := self._were_said(words, world)):"),
("no colours counted an enemy",L,"        elif len(answer) == 1 and not self._an_enemy(world, answer[0]):","        elif len(answer) == 1 and self._no_enemy(world, answer[0]):"),
("ours chased",L,'        return self._none_of_ours(world, which, s) if to == "chase" else s',"        return s"),
("struck are counted",L,"            if vid in items and not (v is not None and R._struck(v)):","            if vid in items:"),
("her: the mark forgotten",L,"        if unstruck(sail):\n            return \"\", sail","        if False:\n            return \"\", sail"),
("boarders by words again",F,"navigation.execute(ship, chase, sail)","navigation.execute(ship, chase)"),
("the reply names none",G,'            return f" ({lookout.where_and_whose(i, world)})"','            return ""')]
for n,f,a,b in P:
    subprocess.run(["git","checkout","-q","-f"]); s=open(f).read(); c=s.count(a)
    if c<1: print("??",n); continue
    open(f,"w").write(s.replace(a,b,1))
    r=subprocess.run([S+"/venv/bin/python","-m","pytest","--slow","-x","-p","no:cacheprovider","-o","addopts=","-q","tests/test_sail_by_name.py"],env={**os.environ,"PYTHONPATH":T},capture_output=True,text=True,timeout=1500)
    o=r.stdout.splitlines(); print("RED  " if r.returncode==1 else "GREEN" if r.returncode==0 else "rc",n,"|",o[-1]); [print("      ",x[:140]) for x in o if x.startswith("FAILED")]; sys.stdout.flush()
subprocess.run(["git","checkout","-q","-f"])
