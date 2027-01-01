"""At night at anchor close west of the Lizard; a brig with a lantern goes round it close to the eastward, two miles off. light.py K"""
import sys; exec(open(sys.argv[1]+'/scene.py').read()); from freesail.world import knowledge
brig=dict(id='mary',description='merchant brig',name='Mary',nation='britain',position='49 57.4 N 5 15.0 W',goal='bound for 49 56.7 N 5 11.4 W',lights='stern lantern')
w=game('49 58.2 N 5 14.6 W',ships=[brig],orders=['let go the best bower'],start='1805-06-12T23:00',wind=(270,10)); L=Log(w); last=None; v=w.vessels.find('Mary'); turned=False
for k in range(100):
    if not turned and v.position.lon_deg>-5.2: e=w.world_order('ship "Mary": bound for 50 02.5 N 5 03.5 W',source=knowledge.OWNER_SOURCE); turned=True
    w.run(60); r=has(w,v); s=seen(w).get('mary')
    for x in L.new(kinds=('lookout','signal'),words=('brig','ail','ight','ship','lantern')): print('   ',w.clock.ship_time.strftime('%H:%M'),x[1],'|',x[2])
    if (r,bool(s))!=last or k%20==0:
        print(f'{w.clock.ship_time:%H:%M} she is at {v.position.lat_deg:.4f} {v.position.lon_deg:.4f}, {nm(w.position,v.position):.1f} miles; the rule of the hull: {r}; the lookout has: {s}')
        if last and bool(s)!=last[1]: [say(w,a) for a in ('what is in sight','the strangers','give chase')]
        last=(r,bool(s))
