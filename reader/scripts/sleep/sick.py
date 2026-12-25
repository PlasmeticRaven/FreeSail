# sick in the sick berth, asleep and called; the badly hurt player called by an officer; ashore, called
import os,sys; sys.argv[1:]=['frigate-36']; src=open(os.environ['S']+'/s/beds.py').read(); exec(src[:src.index("for frm in(")])
def hurt(g,how='is badly hurt'):
    c=g.w.people.captain; print(' WO',one(g.w.world_order(f'aboard: {c.name} {how}').text,120)); g.w.run(5); return c
print('== badly hurt, asleep with the surgeon, a model officer with the deck calls')
g=at_sea('frigate-36',14); h=model(g.w,OFF); g.run(120,show='xx'); g.d.submit('you have the deck'); c=hurt(g); g.T('go below to the surgeon'); _behind(g.w,g.w.needs.take_in_hand(c),awake=18); g.d.submit('sleep'); g.w.run(30); g.seen=[]; print('  asleep',repr(c.needs.asleep),c.where)
for x in('call the captain: the land is close','tell the captain the land is close'):
    r=tools.call(g.w,h.station.name,'submit_order',{'text':x}); g.w.run(3); print('  ',x,'->',one(r,120),'|',c.where,repr(c.needs.asleep),'| told',[one(e.get('text'),260) for e in g.seen if str(e.get('kind','')).startswith(('needs','agent.told','report'))]); g.seen=[]; g.d.submit('sleep'); g.w.run(5)
g.T('put her about')
g.run(3600,show='health|person|captain'); print('  an hour on',c.where,repr(c.needs.asleep)); _behind(g.w,c.needs,awake=18); g.d.submit('sleep'); g.w.run(60); g.w.record(Severity.URGENT,'land.close','Breakers right ahead!'); g.w.run(3); print('  dressed, asleep, called:',c.where)
print('== sick'); 
for how in('is taken sick','is sick','is taken ill with a fever'):
    g=at_sea('frigate-36',14); c=hurt(g,how); g.T('go to the sick berth','sleep'); 
    if c.needs and c.needs.asleep: g.w.record(Severity.URGENT,'land.close','Breakers right ahead!'); g.w.run(3); print('  called:',c.where); g.T('how am i')
