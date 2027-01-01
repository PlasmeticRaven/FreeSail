"""The Medusa, a consort under the Amazon's orders, to the westward of the Lizard; the Amazon keeps station on her and she goes round the Lizard to Falmouth. Said and done while the land is between, and after. station.py K"""
import sys; exec(open(sys.argv[1]+'/scene.py').read())
med=dict(id='medusa',description='frigate',name='Medusa',nation='britain',position='49 56.6 N 5 12.5 W',goal='bound for Falmouth',intent='bound for Falmouth',colours='shown')
w=game('49 58.0 N 5 16.0 W',heading=120,speed=6,ships=[med],orders=['make sail']); L=Log(w); w.run(120); last=None; v=w.vessels.find('Medusa'); say(w,'keep station twenty cables astern of the Medusa'); KIN=('station','lookout.sail','lookout.made','lookout.sighting','helm','lookout.land','order.accepted','hull.','ship.')
for k in range(180):
    w.run(60); r=has(w,v); s=seen(w).get('medusa')
    for x in L.new(kinds=KIN): ('Medusa' in x[2] or 'frigate' in x[2] or 'sail' in x[2] or 'Land' in x[2] or 'aground' in x[2] or 'Helm' in x[2]) and print('   ',w.clock.ship_time.strftime('%H:%M'),x[1],'|',x[2])
    if (r,bool(s))!=last or k%30==0: 
        print(f'{w.clock.ship_time:%H:%M} she is at {format_position(v.position)}, {nm(w.position,v.position):.1f} miles; we at {format_position(w.position)} steering {math.degrees(w.ship.heading):.0f}; rule: {r}; lookout has {s}')
        if last and r!=last[0]: [say(w,a) for a in ('the station','keep station','the strangers')]
        last=(r,bool(s))
