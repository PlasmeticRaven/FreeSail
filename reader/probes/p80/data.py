"""V80: does anything served give away the range, the quarter or the striking of a ship only heard, or seen by her light alone? The same scene at two ranges, struck and not: every difference in the snapshot, the readings and the log's data. From a tree's root."""
import sys,json; M=sys.argv[1]; sys.argv=['x']; exec(open("/tmp/claude-0/s/189813301343/scratchpad/p75/served.py").read().split("w,v=scene(); g=Log")[0])
from freesail.world.geo import destination
from freesail.world import signals as S
pairs={'fog':((0.3,False),(0.45,False),(0.3,True)),'light':((2.0,False),(2.6,False),(2.0,True))}
def flat(o,p=''):
    if isinstance(o,dict):
        for k,x in o.items(): yield from flat(x,f'{p}.{k}')
    elif isinstance(o,(list,tuple)):
        for i,x in enumerate(o): yield from flat(x,f'{p}[{i}]')
    else: yield p,o
def run(far,struck,fire):
    night=M=='light'
    her=dict(id='renard',description='merchant brig' if night else 'frigate',name='Renard',nation='france',position='49 51.7 N 5 20.0 W',goal='bound for 49 40 N 5 20 W',colours='shown')
    w=game('49 51.0 N 5 20.0 W',heading=90,speed=0,start='1805-06-12T22:40' if night else '1805-06-12T10:00',ships=[her],orders=['heave to'],cap=3 if not night else 1); w.run(60); v=w.vessels.find('Renard'); w.submit('beat to quarters'); w.run(300)
    def at(m):
        p=destination(w.position,0.0,m*1852); v.position=p
        if v.crew is not None: v.crew._position=p
    if night: S.vessel_locker(v).lights='stern lantern'
    at(0.6); w.run(60)
    if not night: S.vessel_locker(v).fog_signals=True
    if fire: w.submit('engage the %s to larboard'%('brig' if night else 'frigate'))
    if not night: w.game_scenario.sky={"weather":"fog","visibility":"a cable"}
    n=None
    for m in range(4):
        at(far); w.run(60)
        if n is None: n=len(list(w.log)); v.struck=struck
    at(far); s=json.loads(json.dumps(queries.snapshot(w),default=str)); ev=[dict(kind=e.kind,text=e.text,data=json.loads(json.dumps(getattr(e,'data',None) or {},default=str))) for e in list(w.log)[n:]]
    s.pop('log',None); s.pop('events',None); r={}
    for k in list(w.readings._registry._rows):
        try: r[k]=w.readings[k]
        except Exception: pass
    if far==pairs[M][0][0] and not struck: print('   item',s['lookout']['items'][:2]); print('   said',[w.submit(o).text[:200] for o in ('what is in sight','the nearest land','the land','the lookout')])
    print('sightings',[(x.seen_as,round(x.judged_m)) for x in w.lookout.sightings if x.feature.modern=='renard'],'ships served',len(s['ships']))
    return dict(flat({'snap':s,'read':json.loads(json.dumps(r,default=str)),'ev':ev}))
for fire in (False,True):
    a,b,c=(run(f,s,fire) for f,s in pairs[M])
    for name,x in (('FARTHER',b),('STRUCK',c)):
        d=[k for k in sorted(set(a)|set(x)) if a.get(k)!=x.get(k)]; print('=====',M,'engaged' if fire else 'not engaged',name,len(d),'of',len(a))
        for k in d[:45]: print('  ',k,'|',str(a.get(k))[:110],'|',str(x.get(k))[:110])
