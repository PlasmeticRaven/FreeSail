import subprocess,sys,os,re
S=os.environ['S']; os.chdir(S+'/gp')
K='freesail/api/sail_keys.py'; L='freesail/world/lookout.py'
P=[
('control',[]),
('the key guesses: TWO_ANSWER never said, the order given',[(K,"    if lost:\n        return line, TWO_ANSWER","    if False:\n        return line, TWO_ANSWER")]),
('the key takes its first words unasked',[(K,"            found is not None\n            and not strays\n            and all(","            True or all(")]),
('the distance clause out',[(L,"        if said.distance_m is not None:\n            judged","        if False:\n            judged")]),
('the point clause out',[(L,"        if said.bearing_deg is not None:\n            point = units","        if False:\n            point = units")]),
('the quarter clause out',[(L,"        if said.quarter is not None and heading is not None:\n            part, side = said.quarter\n","        if False:\n            part, side = said.quarter\n")]),
('all the exact words out',[(L,"        for answers in exact:\n            pool","        for answers in ():\n            pool")]),
('the farthest, not the nearest, on a distance',[(L,"estimate_words(s.judged_m) == judged)","estimate_words(s.judged_m) != judged)")]),
]
T=["tests/test_sail_by_name.py","tests/test_sail_keys_pairs.py","tests/test_sail_keys_orders.py::test_the_boat_is_never_pulled_for_the_other_of_two_alike","tests/test_sail_keys_orders.py::test_an_order_that_would_go_to_the_other_is_refused_and_says_two_sail_answer"]
for name,eds in P:
    subprocess.run(['git','checkout','-q','.'],check=True)
    for f,a,b in eds:
        s=open(f).read(); n=s.count(a); print('   found',n); assert n>=1,(name,f)
        # the quarter/distance text may stand in two places: the one in the exact words
        if n>1:
            i=s.index('exact = []'); j=s.index(a,i); s=s[:j]+b+s[j+len(a):]
        else: s=s.replace(a,b)
        open(f,'w').write(s)
    r=subprocess.run([S+'/venv/bin/python','-m','pytest','-q','--slow','-n','2','-p','no:cacheprovider',*T],capture_output=True,text=True)
    print('##',name,'|',r.stdout.strip().splitlines()[-1]); 
    for l in r.stdout.splitlines():
        if l.startswith(('FAILED','ERROR')): print('    ',l[:170])
    sys.stdout.flush()
subprocess.run(['git','checkout','-q','.'])
