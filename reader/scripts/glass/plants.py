import os,subprocess
S=os.environ['S']; T=S+'/gp'; f=T+'/freesail/world/lookout.py'
P=[("no exact words at all","        return self._said_exactly(pool, said, heading)","        return pool"),
("the quarter left out","            exact.append(in_his_words)","            pass"),
("the point left out","            exact.append(lambda s: units.nearest_point_index(math.radians(s.bearing_deg)) == point)","            pass"),
("'a sail' left out","            exact.append(lambda s: not self._sail_said.get(s.feature.id, 0))","            pass"),
("'a ship' left out","            exact.append(lambda s: \"ship\" in _key(self._sail_known.get(s.feature.id, \"\")).split())","            pass"),
("strict: none said exactly, none","            pool = [s for s in pool if answers(s)] or pool","            pool = [s for s in pool if answers(s)]"),
("the quarter without its side","                    side is None or side in words or part in _MIDDLE_LINE","                    True")]
for n,a,b in P:
    subprocess.run(['git','-C',T,'checkout','-q','.'],check=True); s=open(f).read(); assert s.count(a)==1,n; open(f,'w').write(s.replace(a,b))
    r=subprocess.run([S+'/venv/bin/python','-m','pytest','-q','--slow','-p','no:cacheprovider','-n','3','tests/test_sail_by_name.py','tests/test_sail_keys_orders.py::test_an_order_that_would_go_to_the_other_is_refused_and_says_two_sail_answer','tests/test_sail_keys_orders.py::test_the_order_carried_out_is_carried_out_on_her','tests/test_sail_keys_pairs.py::test_at_every_door_the_farther_cutter_by_her_key_is_not_the_nearer','tests/test_sail_keys_pairs.py::test_a_ship_not_the_keys_own_is_refused_though_the_keys_place_was_not_seen'],cwd=T,capture_output=True,text=True,timeout=550)
    F=[l.split('::')[1].split(' - ')[0][:80] for l in r.stdout.splitlines() if l.startswith('FAILED')]; print(f'{n:34s}',f'CAUGHT by {len(F)}: '+'; '.join(F)[:260] if F else 'NOT CAUGHT '+r.stdout.strip().splitlines()[-1][:80],flush=True)
