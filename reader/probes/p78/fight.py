"""V78: a fight fought out by our guns, by day in the open and in a fog that comes down in the midst of it, its whole log hashed and its fight told; then possession. HOW from a tree's root."""
import sys,hashlib; how=sys.argv[1]; sys.argv=['x']; exec(open("/tmp/claude-0/s/189813301343/scratchpad/p75/served.py").read().split("w,v=scene(); g=Log")[0])
from freesail.world.geo import destination
her=dict(id='renard',description='frigate',name='Renard',nation='france',position='49 51.9 N 5 20.0 W',goal='bound for 49 40 N 5 20 W',intent='cruise off the Lizard within 10 miles',colours='shown')
w=game('49 51.0 N 5 20.0 W',heading=90,speed=3,start='1805-06-12T%s'%('22:30' if how=='night' else '10:00'),ships=[her],orders=['make sail'],cap=3); w.run(60); v=w.vessels.find('Renard'); n=len(w.log)
for o in ('beat to quarters','cast loose the guns'): w.submit(o); w.run(400)
def near(d=300.0):
    p=destination(w.position,math.degrees(float(w.ship.heading))-90,d); v.position=p
    c=v.crew
    if c is not None: c._position=p
near(); w.run(61); print(w.submit('engage the frigate to larboard').text[:120]); print(w.submit('fire as the guns bear').text[:100])
for m in range(25):
    near(); 
    if how=='fog' and m==6: w.game_scenario.sky={"weather":"fog","visibility":"a cable"}
    if how=='fog' and m==16: w.game_scenario.sky={"weather":"fine","visibility":"the horizon"}
    w.run(60)
    if m in(4,9,20): print('  min',m,'struck',getattr(v,'struck',None),'|',w.submit('the enemy').text[:110],'|',w.submit('the range').text[:60])
L=list(w.log)[n:]; print('HASH',hashlib.sha256(repr([(e.tick,e.kind,e.text) for e in L]).encode()).hexdigest()[:12],len(L))
print(*[(e.tick,e.kind,e.text[:170]) for e in L if e.kind.startswith(('action','prize'))][:60],sep='\n   '); print(w.submit('take possession').text[:200])
