"""At anchor in Carrick Road; a French brig, known for one, goes behind the land, is turned back after fifty minutes, and opens again. half-hour.py K"""
import sys; exec(open(sys.argv[1]+'/scene.py').read()); from freesail.world import knowledge
her=dict(id='renard',description='merchant brig',name='Renard',nation='france',position='50 07.6 N 5 01.6 W',goal='bound for 50 06.0 N 4 42.0 W',colours='shown')
w=game('50 09.6 N 5 02.1 W',ships=[her],orders=['let go the best bower'],wind=(0,12)); L=Log(w); v=w.vessels.find('Renard'); last=None; gone=None; back=False
ask="".join(sys.argv[3:]); 
for k in range(220):
    w.run(60); r=has(w,v); s=seen(w).get('renard')
    for x in L.new(kinds=('lookout',),words=('brig','ail ','ship')): print('   ',w.clock.ship_time.strftime('%H:%M'),x[1],'|',x[2])
    if (r,bool(s))!=last: print(f'{w.clock.ship_time:%H:%M} she is at {v.position.lat_deg:.3f} {v.position.lon_deg:.3f}, {nm(w.position,v.position):.1f} miles; rule {r}; lookout {s}'); last=(r,bool(s))
    if ask and r=="shut in" and k%5==0: print("      kept:",w.lookout.shut_in(v.id),"minutes since last in sight",k-seenat,"announced",{a:b for a,b in w.lookout._announced.items() if "renard" in a},"minute now",w.clock.tick//60)
    if s: seenat=k
    gone=k if r=='shut in' and gone is None else gone
    if gone is not None and not back and k==gone+(int(sys.argv[2]) if len(sys.argv)>2 else 20): back=True; print('   world:',w.world_order('ship "Renard": bound for 50 06.5 N 5 01.8 W',source=knowledge.OWNER_SOURCE).text[:120])
    if back and s and k>gone+30: print(w.submit('the strangers').text[:200]); break
