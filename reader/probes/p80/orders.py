"""V80: every order and reading that names a ship only heard, or seen by her light alone, said at two ranges: what differs, and what is carried out. From a tree's root."""
import sys; M=sys.argv[1]; sys.argv=['x']; exec(open("/tmp/claude-0/s/189813301343/scratchpad/p75/served.py").read().split("w,v=scene(); g=Log")[0])
from freesail.world.geo import destination
from freesail.world import signals as S
night=M=='light'; K='brig' if night else 'frigate'
O=[f'hail the {K}','hail the Renard',f'send the boat to the {K}','send the boat to the Renard',f'engage the {K}','engage the Renard',f'take possession of the {K}','take possession of the Renard','take possession',f'steer for the {K}',f'keep company with the {K}',f'follow the {K}',f'chase the {K}',f'close with the {K}',f'board the {K}',f'rake the {K}',f'signal to the {K} to heave to',f'look at the {K}',f'the bearing of the {K}',f'the {K}','the enemy','the range','the strangers','the prizes','the guns','small arms','what is in sight','fire',f'fire at the {K}',f'pass within hail of the {K}',f'speak the {K}',f'bring to the {K}']
def run(far,struck,o):
    her=dict(id='renard',description='merchant brig' if night else 'frigate',name='Renard',nation='france',position='49 51.7 N 5 20.0 W',goal='bound for 49 40 N 5 20 W',colours='shown')
    w=game('49 51.0 N 5 20.0 W',heading=90,speed=0,start='1805-06-12T22:40' if night else '1805-06-12T10:00',ships=[her],orders=['heave to'],cap=1); w.run(60); v=w.vessels.find('Renard'); w.submit('beat to quarters'); w.run(300)
    def at(m):
        p=destination(w.position,0.0,m*1852); v.position=p
        if v.crew is not None: v.crew._position=p
    if night: S.vessel_locker(v).lights='stern lantern'
    else: S.vessel_locker(v).fog_signals=True
    at(0.6); w.run(60); w.submit(f'engage the {K} to larboard')
    if not night: w.game_scenario.sky={"weather":"fog","visibility":"a cable"}
    for m in range(2): at(far); w.run(60); v.struck=struck
    at(far); out={}
    for x in o:
        n=len(list(w.log)); t=w.submit(x).text; at(far); out[x]=t+' // '+' / '.join(e.text for e in list(w.log)[n:] if e.text!=t and not e.text.startswith('Order'))[:160]
    return out,[(s.seen_as,round(s.judged_m)) for s in w.lookout.sightings if s.feature.modern=='renard']
a,b={'fog':(0.3,0.9),'light':(2.0,2.6)}[M]
A,s1=run(a,False,O); B,s2=run(b,False,O); C,s3=run(a,True,O); print(s1,s2,s3)
for x in O: print(x,'|',A[x][:330],'' if A[x]==B[x] else '\n    >>FAR '+B[x][:330],'' if A[x]==C[x] else '\n    >>STRUCK '+C[x][:330])
