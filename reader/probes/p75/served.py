"""V74: everything served while a sail is shut in: the page's snapshot, every reading, the picture focused on her, the sail's key; then lost after the half hour; then gone from the sea behind the land; a trunk save. From a tree's root."""
import sys,json,re; sys.path[:0]=["."]
L="/tmp/claude-0/s/189813301343/scratchpad/p68/land"; exec(open(L+"/scene.py").read())
from freesail.api import queries,sail_keys
from freesail.agents import pictures as P
def scene():
    her=dict(id='renard',description='merchant brig',name='Renard',nation='france',position='49 57.0 N 5 13.5 W',goal='bound for 49 56.6 N 5 11.0 W',colours='shown')
    w=game('49 58.2 N 5 14.4 W',heading=180,speed=0,ships=[her],orders=['heave to']); w.run(180); return w,w.vessels.find('Renard')
def hold(w,v,at,n):
    for _ in range(n):
        if at: v.position=Position(*at)
        w.run(60)
def scan(o,words,path=''):
    if isinstance(o,dict):
        for k,x in o.items(): yield from scan(x,words,f'{path}.{k}')
    elif isinstance(o,(list,tuple)):
        for i,x in enumerate(o): yield from scan(x,words,f'{path}[{i}]')
    elif isinstance(o,str) and re.search(words,o,re.I): yield path,o[:130]
def report(w,v,tag):
    s=json.loads(json.dumps(queries.snapshot(w),default=str)); print('--',tag,'| ships served',[(x['key'],round(x['range_m'])) for x in s['ships']],'| her key',sail_keys.key_of(w,v.id) if v else None)
    for p,t in scan({k:x for k,x in s.items() if k not in('log','events')},r'renard|brig|ship-1\b|sail:'): print('   snapshot',p,'|',t)
    r={}
    for k in list(w.readings._registry._rows):
        try: r[k]=w.readings[k]
        except Exception as e: pass
    for p,t in scan(json.loads(json.dumps(r,default=str)),r'renard|brig'): print('   reading',p,'|',t)
w,v=scene(); g=Log(w); g.new(); report(w,v,'in sight'); k0=sail_keys.key_of(w,v.id)
hold(w,v,(49.97,-5.17),5); report(w,v,'shut in'); print('by key',[type(sail_keys.in_sight_by_key(w,k0)).__name__ if hasattr(sail_keys,'in_sight_by_key') else ''])
if '-p' in sys.argv:
    from freesail.ui.painter import Painter,ORBIT
    p=Painter(gl=True,orbit=ORBIT,wait_s=60); seat=P.Seat(hull=w.own,hull_id='the ship',station='captain')
    for n in ('the brig','the merchant brig','the Renard','the sail','her','the frigate',k0):
        x=p.paint_for(w,seat,P.SHIP,'','now','',{'deck':True,'focused_on':n}); print('   picture of',n,'|',x[:200] if isinstance(x,str) else ('DRAWN',x.about[:150]))
    p.close()
hold(w,v,(49.97,-5.17),27); report(w,v,'after the half hour'); print(*g.new(),sep='\n   ')
hold(w,v,(49.95,-5.22),2); report(w,v,'opens late'); print(*g.new(),sep='\n   '); print('same key',k0==sail_keys.key_of(w,v.id))
w,v=scene(); g=Log(w); g.new(); hold(w,v,(49.97,-5.17),3); v.done=True; w.run(120); print('== gone from the sea behind the land:',w.submit('the strangers').text); w.run(60*30); print(*g.new(),sep='\n   ')
