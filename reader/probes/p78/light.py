"""V78: an enemy engaged, then by night beyond a mile with a lantern shown, out of sight but for the light. From a tree's root."""
import sys; sys.argv=['x']; exec(open("/tmp/claude-0/s/189813301343/scratchpad/p75/served.py").read().split("w,v=scene(); g=Log")[0])
from freesail.world.geo import destination
her=dict(id='renard',description='merchant brig',name='Renard',nation='france',position='49 51.7 N 5 20.0 W',goal='bound for 49 40 N 5 20 W',colours='shown')
w=game('49 51.0 N 5 20.0 W',heading=90,speed=0,start='1805-06-12T22:40',ships=[her],orders=['heave to'],cap=1); w.run(60); v=w.vessels.find('Renard'); g=Log(w); w.submit('beat to quarters'); w.run(300)
from freesail.world import signals as S
S.vessel_locker(v).lights='stern lantern'
def at(m):
    for _ in range(2): p=destination(w.position,0.0,m*1852); v.position=p; w.run(60)
    print('==',m,w.daylight,'| rule',has(w,v),'| sightings',[(s.seen_as,round(s.judged_m)) for s in w.lookout.sightings if s.feature.modern=='renard'],*[w.submit(o).text[:160] for o in ('the enemy','the range','what is in sight')],sep='\n    ')
at(0.6); print(w.submit("engage the brig on both sides").text[:90]); at(0.6); at(2.0); g.new(); v.struck=True; at(2.0); print("STRUCK at two miles by night, her light alone seen:",g.new(kinds=("lookout","action","prize"))[-4:]); at(0.7); print(w.submit("take possession of the Renard").text[:200]); at(2.0); v2=w.submit("take possession").text[:200]; print(v2)
