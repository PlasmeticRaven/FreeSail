import subprocess,sys
S='SCRATCH'; W=sys.argv[1]; which=sys.argv[2].split(',')
N='freesail/orders/navigation.py'; V='freesail/orders/verbs.py'; T='freesail/evolutions/scripts.py'
P={'same-course-thirty-degrees':(N,'SAME_COURSE_RAD = math.radians(1.5)','SAME_COURSE_RAD = math.radians(30.0)'),
'shaped-and-chase-belay-nothing':(N,'    belay_for_a_later_course(ship, waited, course)\n    return text, data','    return text, data'),
'in-points-not-read':(V,'data.get("course", data.get("target_heading"))','data.get("course")'),
'missed-stays-forgets-the-later':(N,'    if (extra.get(COURSE_PENDING) or {}).get("crossing") == TILL_ROUND:\n        return','    if False:\n        return'),
'held-till-round-given-at-once':(N,'ready = manoeuvre_in_hand(ship) is None','ready = True'),
'paying-off-takes-the-old':(T,'self.given_paying_off = self.phase == "pay_off"','self.given_paying_off = False'),
'full-and-by-belays-nothing':(V,'    if waited:\n        belay','    if waited and (data.get("course") is not None):\n        belay'),
'dead-astern-mend':(T,'        if off < 0.0:\n            self.not_laid','        if off < 0.5 * units.POINT - math.pi:\n            off = -off\n        if off < 0.0:\n            self.not_laid')}
for k in which:
    f,a,b=P[k]; subprocess.run(['git','-C',f'{S}/{W}','checkout','-q','--','freesail']); p=f'{S}/{W}/{f}'; s=open(p).read(); assert s.count(a)==1,(k,s.count(a)); open(p,'w').write(s.replace(a,b))
    r=subprocess.run(['timeout','1500',f'{S}/v311b/bin/python','-m','pytest','-q','--slow','-o','addopts=','-p','no:cacheprovider','tests/test_queued_wear.py'],cwd=f'{S}/{W}',capture_output=True,text=True).stdout
    print('==',k,[l[:170] for l in r.splitlines() if l.startswith('FAILED') or ' passed' in l or ' failed' in l],flush=True)
subprocess.run(['git','-C',f'{S}/{W}','checkout','-q','--','freesail'])
