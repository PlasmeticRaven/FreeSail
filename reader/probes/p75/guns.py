"""V74: an enemy's guns run out while only her topsails show over the land, and while she is shut in (the land's answer made, for the ground is not low so near). From a tree's root."""
import sys; sys.path[:0]=["."]
L="/tmp/claude-0/s/189813301343/scratchpad/p68/land"; exec(open(L+"/scene.py").read())
from freesail.world import sight,crews
for state in ('open','topsails','shut in'):
    her=dict(id='renard',description='frigate',name='Renard',nation='france',position='49 52.0 N 5 20.0 W',goal='bound for 49 40 N 5 20 W',colours='shown')
    w=game('49 51.0 N 5 20.0 W',heading=90,speed=0,ships=[her],orders=['heave to'],cap=3); w.run(120); v=w.vessels.find('Renard')
    print('==',state,'crew',getattr(v.crew,'shape',None),'miles',round(nm(w.position,v.position),2)); g=Log(w); g.new()
    if v.crew is None: crews.promote(w,v)
    v.crew.submit('heave to')
    print('  hers>',v.crew.submit('beat to quarters').text[:50]); w.run(600)
    print(*g.new(),sep='\n   ')
    print('  her guns as we had them',w.lookout.__dict__.get('_ready_said'))
    real=sight.Ground.hides
    if state!='open': sight.Ground.hides=lambda self,a,b,m,e,d,h,t=0.0: h+1 if state=='shut in' else (d+h)/2
    w.run(180); print('  the rule',has(w,v)); print('  hers>',v.crew.submit('cast loose the guns').text[:80]); w.run(600); print(*g.new(),sep='\n   '); sight.Ground.hides=real
