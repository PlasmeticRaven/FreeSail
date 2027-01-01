"""At anchor in Carrick Road; a brig passes outside Pendennis and St Anthony's Head, from the eastward to the Manacles; by day, and by night with her lantern. carrick.py K [start]"""
import sys; exec(open(sys.argv[1]+'/scene.py').read()); start=sys.argv[2] if len(sys.argv)>2 else '1805-06-12T10:00'
brig=dict(id='betsey',description='merchant brig',name='Betsey',nation='britain',position='50 02.0 N 5 02.0 W',goal='bound for Plymouth',intent='bound for Plymouth',colours='shown',lights='stern lantern')
w=game('50 09.8 N 5 02.1 W',ships=[brig],orders=['let go the best bower'],start=start); L=Log(w); w.run(120); L.new(); v=w.vessels.find('Betsey'); last=None
for k in range(150):
    w.run(60); s=seen(w).get('betsey'); r=has(w,v); 
    for x in L.new(kinds=('lookout','signal'),words=('brig','ail','ight','ship')): print('   ',w.clock.ship_time.strftime('%H:%M'),x[1],'|',x[2])
    if (bool(s),r)!=last or k%30==0: print(f'{w.clock.ship_time:%H:%M} she is at {format_position(v.position)}, {nm(w.position,v.position):.1f} miles; the rule: {r}; the lookout has: {s}'); last=(bool(s),r)
print(w.submit('the lookout').text[:300])
