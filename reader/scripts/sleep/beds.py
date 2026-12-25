# both beds, every way of being called, and the order after; rested and by own order; ashore
import os,sys; ship=sys.argv[1]; sys.argv[1:]=['x',ship]; exec(open(os.environ['S']+'/r/c.py').read().split("SC=dict(mcap")[0])
from tests.test_people import _behind
from freesail.core.events import Severity
from freesail.world import reports
def bed(frm,officer=False,hour=20):
    g=at_sea(ship,hour); h=None
    if officer: h=model(g.w,OFF); g.run(120,show='xx'); g.d.submit('you have the deck')
    if frm=='cabin': g.d.submit('go below')
    if frm=='gunroom': g.d.submit('go below'); print('   ',one(g.d.submit('go to the gunroom').text,80))
    if frm=='hold': print('   ',one(g.d.submit('go to the hold').text,80))
    g.run(120,show='xx'); c=g.w.people.captain; _behind(g.w,g.w.needs.take_in_hand(c),awake=18); r=g.d.submit('sleep'); g.run(300,show='xx'); g.seen=[]; assert c.needs.asleep,(r.text,c.where); return g,h,c
def res(g,c,label,order='put her about'):
    g.w.run(2); told=[one(e.get('text'),90) for e in g.seen if str(e.get('kind','')).startswith('needs')]; g.seen=[]
    wh=c.where; e=g.d.submit(order); print(f'  {label:52} asleep={c.needs.asleep!r} at {wh} | told {told} | {order}: {"TAKEN" if e.kind!="order.rejected" else "REFUSED"} {one(e.text,100)} | then {c.where}')
for frm in('quarterdeck','cabin','gunroom','hold'):
    print('== asleep from',frm)
    try: g,h,c=bed(frm)
    except Exception as e: print('   cannot:',repr(e)[:200]); continue
    g.w.record(Severity.URGENT,'land.close','Breakers right ahead!'); res(g,c,'urgent line')
    g,h,c=bed(frm); reports.send_for_the_captain(g.w,'land close ahead!','land.close'); res(g,c,"the officer's book sends",'wear ship')
    g,h,c=bed(frm); res(g,c,'own order'); 
    g,h,c=bed(frm); g.d.submit('how am i'); res(g,c,'own question, then an order')
    g,h,c=bed(frm); k=0
    while c.needs.asleep and k<900: g.w.run(60); k+=1
    res(g,c,'rested')
    if ship=='frigate-36':
        for x in('call the captain','call the captain: the land is close','tell the captain the land is close','send for the captain','ask the captain whether to wear'):
            g,h,c=bed(frm,True); r=tools.call(g.w,h.station.name,'submit_order',{'text':x}); g.w.run(2); res(g,c,'officer: '+x,'wear ship')
