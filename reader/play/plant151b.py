import subprocess,os
S="/tmp/claude-0/s/268865888708/scratchpad"; T=S+"/pl"; os.chdir(T)
for n,f,a,b,t in [
("told again","freesail/world/people.py","                told.discard(other)\n            if metres / units","                pass\n            if metres / units","tests/test_parted_from_her_own.py"),
("held person moved","freesail/world/orders.py",'    _touch(world, "person.move", hull=target, persons=[person])\n    _no_held_person(world, person)\n    try:','    try:',"tests/test_director_moves_a_person_aboard.py"),
("lent hands drawn past hers","freesail/world/dealings.py","","","")]:
    if not a: continue
    subprocess.run(["git","checkout","-q","-f"]); s=open(f).read(); assert s.count(a)==1,n
    open(f,"w").write(s.replace(a,b))
    r=subprocess.run([S+"/venv/bin/python","-m","pytest","--slow","-p","no:cacheprovider","-o","addopts=","-q",t],env={**os.environ,"PYTHONPATH":T},capture_output=True,text=True,timeout=500)
    print("RED" if r.returncode==1 else "GREEN" if r.returncode==0 else r.returncode,n,r.stdout.splitlines()[-1][:150])
subprocess.run(["git","checkout","-q","-f"])
