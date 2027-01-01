"""The low neck by the Dodman's east: the Amazon inside lies at anchor, a brig passes outside. Her topsails over the low land. neck.py K"""
import sys; exec(open(sys.argv[1]+'/scene.py').read())
brig=dict(id='nancy',description='merchant brig',name='Nancy',nation='britain',position='50 14.6 N 4 46.3 W',goal='bound for 50 06 N 4 47 W',colours='shown')
w=game('50 12.95 N 4 51.42 W',ships=[brig],orders=['let go the best bower'],wind=(0,12)); L=Log(w); last=None; v=w.vessels.find('Nancy')
print(w.submit('the soundings').text[:150])
for k in range(200):
    w.run(60); r=has(w,v); s=seen(w).get('nancy')
    for x in L.new(kinds=('lookout','signal'),words=('brig','ail','ight','ship')): print('   ',w.clock.ship_time.strftime('%H:%M'),x[1],'|',x[2])
    if (r,bool(s))!=last: print(f'{w.clock.ship_time:%H:%M} she is at {format_position(v.position)}, {nm(w.position,v.position):.1f} miles; the rule: {r}; the lookout has: {s}'); last=(r,bool(s)); r=='topsails' and [say(w,a) for a in ('what is in sight','the stranger','her colours','the glass on the sail')]
