"""A consort in company with a scripted officer of the watch seated aboard her: how often is he woken, and by what, over two days of the climate's weather. officer.py K HOURS [bundle|standby|rain]"""
import sys; exec(open(sys.argv[1]+'/scene.py').read()); H=int(sys.argv[2]); how=sys.argv[3] if len(sys.argv)>3 else 'bundle'
from freesail.agents.harness import Harness; from freesail.agents.agent import SamplingPolicy, officer as officer_station; from freesail.agents.fake import Fake, call; from freesail.agents.model import Reply
S=[dict(id='medusa',description='frigate',name='Medusa',nation='britain',position='49 50 N 5 05 W',goal='patrolling off the Lizard within 10 miles',intent='keep the station off the Lizard within 10 miles')]
w=sea(None,S,start='1805-11-20T06:00',weather=dict(climatology=True) if how!='fogs' else dict(systems=[dict(name='the low',kind='low',radius_km=500,fronts=dict(warm_deg=120,cold_deg=250),track=[dict(at='1805-11-19T00:00',x_km=-600,y_km=100,hpa=985),dict(at='1805-11-23T00:00',x_km=900,y_km=100,hpa=985)])],climatology=False,background=dict(hpa=1015))); w.run(120); v=w.sea_vessels.find('Medusa'); hull=v.crew; print('crewed',hull is not None)
why=[]
def act(s,turns):
    import json
    try: d=s if isinstance(s,dict) else json.loads(s)
    except Exception: d={'reason':str(s)[:200],'log':[]}
    why.append((w.clock.tick,str(d.get('reason'))[:80],[str(x.get('text') if isinstance(x,dict) else x)[:80] for x in d.get('log',[])][-3:]))
    if how in('standby','fogs'): return Reply(calls=(call('stand_by',until='a change in the sky or eight bells'),))
    if how=='urgent': return Reply(calls=(call('stand_by',until='eight bells'),))
    return Reply(text='Nothing to add; carrying on.')
p=SamplingPolicy.in_lockstep(1800 if how=='bundle' else None,'notable','urgent') if how=='bundle' else SamplingPolicy.in_lockstep(14400,'notable','urgent'); h=Harness(hull,officer_station(p,world=hull,patience_s=10**7),Fake([act],loop=True)); h.start(); hull.__dict__
w.run(H*3600)
print(how,'woken',len(why),'times in',H,'hours'); import collections; print(collections.Counter(r[:60] for _,r,_ in why).most_common(14)); [print('  ',str(w.clock.start+__import__('datetime').timedelta(seconds=t))[8:16],r,l) for t,r,l in why]
L=[(str(w.clock.start+__import__('datetime').timedelta(seconds=e.tick))[8:16],e.severity.name,e.text[:70]) for e in hull.log if e.kind.startswith('weather')]; print("weather lines in the consort's log",len(L),L[:16]); print("in the first ship's",len([e for e in w.first_hull.log if e.kind in('weather.sky','weather.change')]))
