import subprocess
S='SCRATCH'; W='c1'; F='freesail/world/captains.py'
subprocess.run(['git','-C',f'{S}/{W}','checkout','-q','-f','9f981ace5348b2222cc86c6551f8ce8e0632c2d6'])
P={'dangers-not-asked':('        return not foul or bool(its_foul)\n','        return True\n'),
'own-leg-counts-for-nothing':('(wants if its is None else min(wants, its[0]))','wants'),
'a-fathom-under-her-not-asked':('wants = figures.draught_m + units.FATHOM\n        # (a cent','wants = figures.draught_m\n        # (a cent'),
'never-abeam':('if self._abeam(leg) or self._line_on_serves','if self._line_on_serves'),
'the-book-not-written-again':('            self._reload_leg_book()\n            self._shape_leg(why="to come up with it','            self._shape_leg(why="to come up with it'),
'dangers-nearer-mend':('        return not foul or bool(its_foul)\n','        own = {f.id: off for f, off, _ in its_foul}\n        return all(f.id in own and off >= own[f.id] - 20.0 for f, off, _ in foul)\n')}
for k,(a,b) in P.items():
    subprocess.run(['git','-C',f'{S}/{W}','checkout','-q','--','freesail']); p=f'{S}/{W}/{F}'; s=open(p).read(); assert s.count(a)==1,(k,s.count(a)); open(p,'w').write(s.replace(a,b))
    r=subprocess.run(['timeout','900',f'{S}/v311b/bin/python','-m','pytest','-q','--slow','-o','addopts=','-p','no:cacheprovider','tests/test_marks_come_up_with.py'],cwd=f'{S}/{W}',capture_output=True,text=True).stdout
    print('==',k,[l[:150] for l in r.splitlines() if l.startswith('FAILED') or ' passed' in l or ' failed' in l],flush=True)
subprocess.run(['git','-C',f'{S}/{W}','checkout','-q','--','freesail'])
