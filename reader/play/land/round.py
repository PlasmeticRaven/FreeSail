"""Round the Lizard in another's wake: she (chase, or the Medusa as flag) goes close round the Lizard and up to the north-eastward; the Amazon, two miles and more to the north-west, comes after. round.py K chase|station|free [far|crewed]"""
import sys; exec(open(sys.argv[1]+'/scene.py').read()); M=sys.argv[2]; from freesail.world import knowledge
name,desc,nat=('Medusa','frigate','britain') if M=='station' else ('Renard','merchant brig','france')
her=dict(id=name.lower(),description=desc,name=name,nation=nat,position='49 57.6 N 5 15.0 W',goal='bound for 49 56.6 N 5 11.0 W',colours='shown')
w=game('50 00.3 N 5 17.0 W',heading=165,speed=6,ships=[her],orders=['make sail']); L=Log(w); v=w.vessels.find(name); last=None; w.run(120)
say(w,{'chase':'give chase','station':'keep station twenty cables astern of the Medusa','free':'steer south'}[M])
way=[Position(49.938,-5.235),Position(49.935,-5.17),Position(49.955,-5.12),Position(50.02,-5.05)]; leg=0; turned=False
KIN=('station','lookout.sail','lookout.made','lookout.sighting','sail.out','sail.in_st','lookout.land_ahead','sail.station','chase','helm.set')
for k in range(170):
    if not turned and v.position.lon_deg>-5.19: e=w.world_order(f'ship "{name}": bound for 50 02.5 N 5 03.5 W',source=knowledge.OWNER_SOURCE); turned=True; print('   world:',e.text[:160])
    if k%5==0 and (M!='station' or True):
        b,d=bearing_and_distance(w.position,way[leg]); 
        if d<700 and leg<3: leg+=1; b,d=bearing_and_distance(w.position,way[leg])
        b=b if abs(b)>6.4 else math.degrees(b); w.submit(f'steer {b%360:.0f}')
    w.run(60); r=has(w,v); s=seen(w).get(name.lower())
    for x in L.new(kinds=KIN):
        if any(t in x[2] for t in ('brig','sail','ship','frigate','Medusa','Land','Renard','stranger','aground')) and 'Helm ordered: steer' not in x[2][:22]: print('   ',w.clock.ship_time.strftime('%H:%M'),x[1],'|',x[2])
    if (r,bool(s))!=last or k%20==0:
        print(f'{w.clock.ship_time:%H:%M} she is at {format_position(v.position)}, {nm(w.position,v.position):.1f} miles; we at {format_position(w.position)} steering {math.degrees(w.ship.heading):.0f}; rule: {r}; lookout has {s}')
        if last and r!=last[0]:
            for a in ('give chase','give chase to the brig','the bearing of the brig','the strangers','a sail in sight','the chase') if M=='chase' else ('the station','keep station','keep station twenty cables astern of the Medusa','the squadron'): say(w,a)
        last=(r,bool(s))
