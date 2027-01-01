"""The boat's errand, a signal and a hail to a brig under a mile off with Pendennis between. errand.py K"""
import sys; exec(open(sys.argv[1]+'/scene.py').read())
a=dict(id='nancy',description='merchant brig',name='Nancy',nation='britain',position='50 08.45 N 5 03.3 W',lies='at anchor',goal='patrolling off Falmouth within 5 miles',free_intent='lie at an anchor and wait')
w=game('50 08.95 N 5 02.25 W',ships=[a],orders=['let go the best bower'],wind=(270,8)); w.run(120); v=w.vessels.find('Nancy'); print(seen(w),has(w,v),round(nm(w.position,v.position),2)); L=Log(w); L.new()
for o in ('send the boat to the Nancy with Mr Pearce','hail the Nancy','signal the Nancy to close','the squadron'): say(w,o)
for k in range(60):
    w.run(60)
    for x in L.new(kinds=('boat','person','order.rej','lookout.sail','lookout.made','hail','signal')): print('   ',w.clock.ship_time.strftime('%H:%M'),x[1],'|',x[2])
