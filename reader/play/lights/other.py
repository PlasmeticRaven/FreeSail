"""Rain with a mile's visibility; guns alone; repeat; fog; the signals in order; plan-sailed ships. other.py K"""
import sys; K_=sys.argv[1]; exec(open(K_+'/scene.py').read())
def go(tag,ships,orders,wait=900,**k):
    print('\n==',tag); w=world(ships,**k); w.run(180); vs=[w.vessels.find(s['name']) for s in ships]; t=w.clock.tick; print('  ',[(v.name,round(nm(w,v),2),v.detail) for v in vs])
    for o in orders: 
        if isinstance(o,int): w.run(o)
        else: say(w,o)
    w.run(wait)
    for v in vs: print('  ',v.name,'|',[(x[0]-t,x[2][:110]) for x in lines(crewlog(v),t) if x[1] in('signal.seen','signal.read','signal.made','signal.answered')],story(v) if v.detail!='crewed' else '', f'{v.speed_kn:.1f} kn head {v.heading_deg:.0f}')
    print('   WE |',[(x[0]-t,x[2][:110]) for x in lines(w.log,t) if x[1]!='signal.ordered'],flush=True); return w
for mi in (() if len(sys.argv)>2 else (0.6,0.9,1.6)): go(f'rain, a mile to be seen, {mi}',[consort(mi)],['make the signal to heave to'],rain=True,vis='a mile')
go('guns alone, both dark, 1.8',[consort(1.8)],['make the signal: alter course to starboard']); go('guns alone, our lantern, 1.8',[consort(1.8)],['hoist the stern lantern','make the signal: alter course to starboard'])
go('guns alone, dark, 0.7',[consort(0.7)],['make the signal: alter course to starboard']); 
if len(sys.argv)>2: pass
go('fog by night, 0.06',[consort(0.06)],['make the signal to heave to'],fog=True); go('fog by night, 1.2',[consort(1.2)],['make the signal to heave to'],fog=True); go('fog by day, 1.2',[consort(1.2)],['make the signal to heave to'],fog=True,start='1805-06-12T11:00')
go('an evening of signals, 1.8',[consort(1.8)],['make the signal to reef the topsails',900,'make the signal to shorten sail',900,'make the signal to make more sail',900,'make the signal to tack',1200,'make the signal: enemy in sight'],wait=900)
go('four in company, the cap two: two sailed by their plans',[consort(0.7),consort(1.5,name='Nimble',desc='brig-sloop',bears=60),consort(1.5,name='Lark',desc='cutter',bears=120),consort(2.5,name='Juno',bears=100)],['make the signal to heave to'],cap=2)
for start in ('1805-06-12T23:00','1805-06-12T11:00'): go('a merchant with no captain, under our orders, 1.5 '+start[11:],[consort(1.5,far=True,name='Nancy',desc='merchant brig')],['make the signal to heave to'],start=start)
w=go('two consorts, their lanterns lit, 1.5 and 1.8',[consort(1.5,True,name='Nimble',desc='brig-sloop',bears=45),consort(1.8,True,bears=120)],['make the signal to heave to'])
print('   every line of ours on lights and signals:',[(e.tick,e.kind,e.text[:120]) for e in w.log if e.kind.startswith(('signal','lookout')) and e.tick>100])
