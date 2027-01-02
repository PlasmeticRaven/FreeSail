"""V77: what is told and served of a ship hidden: struck unseen, a prize, asked for by name near and far, gone; behind the land and in a fog. From a tree's root."""
import sys; sys.argv=['x']; exec(open("/tmp/claude-0/s/189813301343/scratchpad/p75/served.py").read().split("w,v=scene(); g=Log")[0])
from freesail.api import prize_readings as PR
def ask(w,*os):
    for o in os: 
        try: t=w.submit(o).text
        except Exception as e: t=f'{type(e).__name__} {e}'
        print('   >',o,'|',t[:230])
def struck(w,tag):
    s=json.loads(json.dumps(queries.snapshot(w),default=str)); r={}
    for k in list(w.readings._registry._rows):
        try: r[k]=w.readings[k]
        except Exception: pass
    got=list(scan({k:x for k,x in s.items() if k not in('log','events')},r'struck|renard|nancy'))+list(scan(json.loads(json.dumps(r,default=str)),r'struck|renard|nancy')); print('   ',tag,'named or struck:',got[:12],'| ships',len(s['ships']))
print('== behind the land'); w,v=scene(); g=Log(w); ask(w,'beat to quarters'); w.run(600); ask(w,'engage the brig'); g.new()
hold(w,v,(49.97,-5.17),2); print('prize',PR._where_words(w,v)); v.struck=True; hold(w,v,(49.97,-5.17),4); struck(w,'shut in'); print(*g.new(kinds=('action','lookout')),sep='\n   ')
ask(w,'hail the Renard','hail the brig','send the boat to the Renard','send the boat to the brig','take possession of the Renard','take possession of the brig','pull for the Renard','engage the Renard','give chase to the Renard','where is the Renard','the bearing of the Renard','engage her','the prizes')
hold(w,v,(49.955,-5.22),2); print('opens:',*g.new(kinds=('action','lookout')),sep='\n   ')
hold(w,v,(49.97,-5.17),35); print('past the half hour:'); ask(w,'hail the Renard','hail the brig','take possession of the brig','the strangers'); print('prize',PR._where_words(w,v)); print(*g.new(kinds=('action','lookout')),sep='\n   ')
print('== in a fog, near'); w,v=scene(); g=Log(w); w.run(60); w.game_scenario.sky={"weather":"fog","visibility":"a cable"}; w.scenario.sky=w.game_scenario.sky
for d in (3.0,0.7,0.3):
    hold(w,v,None,0); from freesail.world.geo import destination
    at=destination(w.position,90.0,d*1852); hold(w,v,(at.lat_deg,at.lon_deg),3); print(' miles',d,'rule',has(w,v),'sees',seen(w).get('renard')); ask(w,'hail the Renard','send the boat to the Renard','take possession of the Renard','where is the Renard')
v.struck=True; hold(w,v,(at.lat_deg,at.lon_deg),3); struck(w,'fog'); print(*g.new(kinds=('action','lookout')),sep='\n   ')
