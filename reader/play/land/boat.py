"""The Amazon at anchor in Carrick Road; her boat is sent to a brig which lies to outside, half behind Pendennis, and the captain goes himself in the launch to one behind a point. boat.py K"""
import sys; exec(open(sys.argv[1]+'/scene.py').read())
brig=dict(id='nancy',description='merchant brig',name='Nancy',nation='britain',position=sys.argv[2] if len(sys.argv)>2 else '50 08.3 N 5 03.2 W',lies='at anchor',goal='patrolling off Falmouth within 5 miles',free_intent='lie at an anchor and wait',colours='shown')
w=game(sys.argv[3] if len(sys.argv)>3 else '50 09.0 N 5 01.9 W',ships=[brig],orders=['let go the best bower'],wind=(270,8)); L=Log(w); w.run(300); v=w.vessels.find('Nancy'); print('the rule',has(w,v),f'{nm(w.position,v.position):.2f} miles',seen(w)); [print('   ',x) for x in L.new(kinds=('lookout',),words=('brig','ail'))]
for o in ('send the boat to the Nancy','go to the launch','give way','pull for the Nancy','pull for the brig'): say(w,o)
last=None
for k in range(90):
    w.run(60); b=w.own; 
    for e in list(b.log)[-6:]:
        if e.tick>w.clock.tick-60 and not e.kind.startswith(('weather','hull')): print('   ',w.clock.ship_time.strftime('%H:%M'),b.id,e.kind,'|',e.text[:230])
    r=has(w,v,b); 
    if r!=last or k%15==0: print(f'{w.clock.ship_time:%H:%M} {b.id} at {format_position(b.position)}; the Nancy {nm(b.position,v.position):.2f} miles; the boat has: {r}; ship: {has(w,v,w.players)}'); last=r
    if k==20: say(w,'pull for the Nancy')
    if k==60: say(w,'come alongside')
