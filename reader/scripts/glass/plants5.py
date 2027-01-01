import subprocess,sys,os
S=os.environ['S']; os.chdir(S+'/ws5q'); L='freesail/world/lookout.py'; F='freesail/orders/fight.py'; G='freesail/orders/gunnery.py'; A='freesail/orders/sails.py'; K='freesail/api/sail_keys.py'
P=[('control',[]),
('the true distance back',[(L,"return (lambda s: s.judged_m) if world else (lambda s: s.distance_m)","return lambda s: s.distance_m")]),
('the boarders given words again',[(F,"navigation.execute(ship, chase, sail)","navigation.execute(ship, chase)")]),
('far is four times',[(L,"FAR_BEYOND = 2.0","FAR_BEYOND = 4.0")]),
('far is one and a half',[(L,"FAR_BEYOND = 2.0","FAR_BEYOND = 1.5")]),
('a struck ship may be meant',[(L,"            if vid in items and not (v is not None and R._struck(v)):","            if vid in items:")]),
('the ship engaged is not the one meant',[(L,"        if engaged and any(str(i[\"id\"]) == str(engaged) for i in answer):","        if False:")]),
('old lines are not kept',[(L,"        kept = self.__dict__.get(\"_lines\") or {}\n        return [","        kept = {}\n        return [")]),
('the boarders\' finder is the chase\'s',[(A,"(_chase_words, _board)","(_chase_words, _chase)")]),
('a key has no "nearer" or "farther"',[(K,"            if len(items) > 1:\n                from freesail.world.lookout import RANKS","            if False:\n                from freesail.world.lookout import RANKS")]),
('the chase may take one of ours',[(L,'return self._none_of_ours(world, which, s) if to == "chase" else s','return s')]),
('one of our own colours alone is taken',[(L,"elif len(others) > 1 or self._of_our_side(world, answer[0]):","elif len(others) > 1:")]),
]
T=["tests/test_sail_by_name.py","tests/test_sail_keys_orders.py","tests/test_sail_keys_pairs.py","tests/test_sail_keys_ours.py"]
for name,eds in P:
    subprocess.run(['git','checkout','-q','.'],check=True); bad=None
    for f,a,b in eds:
        s=open(f).read()
        if s.count(a)!=1: bad=s.count(a); break
        open(f,'w').write(s.replace(a,b))
    if bad is not None: print('##',name,'| NOT PLANTED',bad); continue
    r=subprocess.run([S+'/venv/bin/python','-m','pytest','-q','-n','4','-p','no:cacheprovider',*T,'-k','test_sail_by_name or two_alike or farther_cutter or keys_own or never_for_a_ship_of_ours or fired_into or nearer_whichever'],capture_output=True,text=True)
    red=sorted({l.split(' - ')[0][7:] for l in r.stdout.splitlines() if l.startswith('FAILED')}); print('##',name,'|',len(red),'red',sorted({b.split('::')[0][6:-3]+'::'+b.split('::')[1].split('[')[0][:80] for b in red})); sys.stdout.flush()
subprocess.run(['git','checkout','-q','.'])
