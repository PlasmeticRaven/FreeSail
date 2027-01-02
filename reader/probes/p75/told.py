"""V74: what is told of a ship behind the land by the places that judge by a distance of their own: her colours struck, a prize's whereabouts, a ship put there by the director. From a tree's root."""
import sys; sys.path[:0]=["."]
L="/tmp/claude-0/s/189813301343/scratchpad/p68/land"; exec(open(L+"/scene.py").read())
from freesail.api import prize_readings as PR
her=dict(id='renard',description='merchant brig',name='Renard',nation='france',position='49 57.0 N 5 13.5 W',goal='bound for 49 56.6 N 5 11.0 W',colours='shown')
w=game('49 58.2 N 5 14.4 W',heading=180,speed=0,ships=[her],orders=['heave to']); w.run(180); v=w.vessels.find('Renard'); g=Log(w); g.new()
print('in sight',[i['words'] for i in w.readings['strangers']['items']])
def hold(at,n):
    for _ in range(n): v.position=Position(*at); w.run(60)
hold((49.97,-5.17),3); print('behind: strangers',w.readings['strangers']['words'],'| miles',round(nm(w.position,v.position),2)); print(*g.new(),sep='\n  ')
print('a prize is told',PR._where_words(w,v))
try:
    from freesail.world import orders as O; b='brig "Nova" at 49 58.2 N 5 10.2 W, of Spain, bound for Falmouth'
    for f in ('ship: a merchant brig "Nova" of Spain at 49 58.2 N 5 10.2 W, bound for Falmouth',): print('director',w.world_order(f).text[:400])
except Exception as e: print('order',type(e).__name__,str(e)[:300])
v.struck=True; w.submit('beat to quarters'); hold((49.97,-5.17),5); print('struck behind the land:',*[x for x in g.new(kinds=('action','lookout'))],sep='\n  ')
