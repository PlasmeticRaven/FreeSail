"""At night, hove to close west of the Lizard; a brig with a lantern goes round it to the eastward a mile and more off. light.py K"""
import sys; exec(open(sys.argv[1]+'/scene.py').read())
brig=dict(id='mary',description='merchant brig',name='Mary',nation='britain',position='49 57.1 N 5 16.0 W',goal='bound for Falmouth',intent='bound for Falmouth',lights='stern lantern')
w=game('49 58.6 N 5 14.5 W',ships=[brig],orders=['let go the best bower'],start='1805-06-12T23:00',wind=(270,14)); L=Log(w); last=None; v=w.vessels.find('Mary')
print(say(w,'the position').kind, getattr(v.signals,'lights',None) if hasattr(v,'signals') else None)
for k in range(180):
    w.run(60); r=has(w,v); s=seen(w).get('mary')
    for x in L.new(kinds=('lookout','signal'),words=('brig','ail','ight','ship','lantern')): print('   ',w.clock.ship_time.strftime('%H:%M'),x[1],'|',x[2])
    if (r,bool(s))!=last or k%20==0: print(f'{w.clock.ship_time:%H:%M} she is at {format_position(v.position)}, {nm(w.position,v.position):.1f} miles; the rule of the hull: {r}; the lookout has: {s}'); last=(r,bool(s))
