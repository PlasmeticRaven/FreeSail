import subprocess,os,sys
S="/tmp/claude-0/s/268865888708/scratchpad"; T=S+"/pl"; os.chdir(T)
L="freesail/world/lookout.py"; G="freesail/orders/gunnery.py"; F="freesail/orders/fight.py"
P=[("guns never ask",G,"    if which:\n        raise OrderError(which)","    if False:\n        raise OrderError(which)"),
("boarders never ask",F,"        if asked:\n            raise OrderError(asked)","        if False:\n            raise OrderError(asked)"),
("a friend near is taken",L,"            elif self._no_enemy(world, near):\n                asked = answer","            elif False:\n                asked = answer"),
("the friend who fits the old line",L,"            if any(not self._no_enemy(world, i) for i in loose):","            if False:"),
("far beyond is 20",L,"FAR_BEYOND = 2.0","FAR_BEYOND = 20.0"),
("far beyond is 1.05",L,"FAR_BEYOND = 2.0","FAR_BEYOND = 1.05"),
("colours first made out",L,"            known = v.words_at(level)","            known = known"),
("the reply names none",G,'            return f" ({lookout.where_and_whose(i, world)})"','            return ""'),
("true distance",L,"    return (lambda s: s.judged_m) if world is not None else (lambda s: s.distance_m)","    return lambda s: s.distance_m"),
("struck are counted",L,"            if vid in items and not (v is not None and R._struck(v)):","            if vid in items:"),
("ours not known",L,"        if self.surely_ours(world, v):\n            return True\n        own","        own")]
for n,f,a,b in P:
    subprocess.run(["git","checkout","-q","-f"]); s=open(f).read(); c=s.count(a)
    if c<1: print("??",n); continue
    open(f,"w").write(s.replace(a,b,1))
    r=subprocess.run([S+"/venv/bin/python","-m","pytest","--slow","-p","no:cacheprovider","-o","addopts=","-q","tests/test_sail_by_name.py"],env={**os.environ,"PYTHONPATH":T},capture_output=True,text=True,timeout=1500)
    o=r.stdout.splitlines(); print("RED  " if r.returncode==1 else "GREEN" if r.returncode==0 else "rc",n,"|",o[-1]); [print("      ",x[:140]) for x in o if x.startswith("FAILED")]; sys.stdout.flush()
