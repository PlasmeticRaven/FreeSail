"""V78: an enemy engaged and then close by in a fog, heard and not seen: what the lookout says of her, and the readings. MILES from a tree's root."""
import sys; sys.argv=['x']; exec(open("/tmp/claude-0/s/189813301343/scratchpad/p75/served.py").read().split("w,v=scene(); g=Log")[0])
from freesail.world.geo import destination
her=dict(id='renard',description='frigate',name='Renard',nation='france',position='49 51.9 N 5 20.0 W',goal='bound for 49 40 N 5 20 W',intent='cruise off the Lizard within 10 miles',colours='shown')
for d in (0.3,0.45,0.9,1.6):
    w=game('49 51.0 N 5 20.0 W',heading=90,speed=0,ships=[her],orders=['heave to'],cap=3); w.run(60); v=w.vessels.find('Renard'); g=Log(w)
    w.submit('beat to quarters'); w.run(300)
    def at(m=d):
        p=destination(w.position,0.0,m*1852); v.position=p
        if v.crew is not None: v.crew._position=p
    at(1.0); w.run(60); w.submit('engage the frigate to larboard')
    w.game_scenario.sky={"weather":"fog","visibility":"a cable"}; g.new()
    for m in range(4): at(); w.run(60)
    at(); print('==',d,'miles',round(nm(w.position,v.position)*10,1),'cables | rule',has(w,v),'| sightings',[(s.seen_as,round(s.judged_m),s.bearing_deg and round(s.bearing_deg)) for s in w.lookout.sightings if s.feature.modern=='renard'])
    for o in ('the enemy','the range','what is in sight','the strangers'): print('   ',o,'|',w.submit(o).text[:230])
    print('    log',g.new(kinds=('lookout','action'))[-5:],flush=True)
