import subprocess,sys,os
S=os.environ['S']; os.chdir(S+'/wsp'); L='freesail/world/lookout.py'; F='freesail/orders/fight.py'; G='freesail/orders/gunnery.py'
P=[('control',[]),
('the true distance back',[(L,"return (lambda s: s.judged_m) if world is not None else (lambda s: s.distance_m)","return lambda s: s.distance_m")]),
('the guns never ask',[(G,"    if which:\n        raise OrderError(which)","    if False:\n        raise OrderError(which)")]),
('the boarders never ask',[(F,"        if asked:\n","        if False:\n")]),
('the friend near is meant (no asking for a friend)',[(L,"            elif self._no_enemy(world, near):\n                asked = answer","            elif False:\n                asked = answer")]),
('the worse case: one friend left is taken',[(L,"        if len(answer) == 1 and self._no_enemy(world, answer[0]):","        if False:")]),
('a neutral is no friend (surely ours alone)',[(L,"return bool(shown and own and nations and not nations.at_war(str(shown), str(own)))","return False")]),
('twice as far is four times',[(L,"FAR_BEYOND = 2.0","FAR_BEYOND = 4.0")]),
('twice as far is one and a half',[(L,"FAR_BEYOND = 2.0","FAR_BEYOND = 1.5")]),
('the colours she was made out under',[(L,"            known = v.words_at(level)\n        made","            pass\n        made")]),
('meant: the words as typed',[(F,"            which = lookout.meant(str(which), world)","            which = which")]),
('a struck ship is asked about',[(L,"if vid in items and not (v is not None and R._struck(v)):","if vid in items:")]),
]
T=["tests/test_sail_by_name.py","tests/test_sail_keys_orders.py::test_the_boat_is_never_pulled_for_the_other_of_two_alike"]
for name,eds in P:
    subprocess.run(['git','checkout','-q','.'],check=True)
    for f,a,b in eds:
        s=open(f).read(); assert s.count(a)==1,(name,s.count(a)); open(f,'w').write(s.replace(a,b))
    r=subprocess.run([S+'/venv/bin/python','-m','pytest','-q','--slow','-n','3','-p','no:cacheprovider',*T],capture_output=True,text=True)
    bad=sorted({l.split(' - ')[0][7:] for l in r.stdout.splitlines() if l.startswith('FAILED')}); print('##',name,'|',len(bad),'red'); [print('    ',b.split('::')[1][:130]) for b in bad]; sys.stdout.flush()
subprocess.run(['git','checkout','-q','.'])
