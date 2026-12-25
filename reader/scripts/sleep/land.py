import os,sys; frm=sys.argv[2]; sys.argv[1:]=['x','topsail-schooner']; exec(open(os.environ['S']+'/r/lib.py').read()); from tests.test_people import _behind
ship='topsail-schooner'; g=at_sea(ship,21,pos={"lat_deg":49.90,"lon_deg":-5.20},wind=14.0); n=len(g.w.log); g.T('steer north')
if frm!='deck': g.T('go below')
g.run(3*3600//4,show='xx')
if frm!='awake': _behind(g.w,g.w.needs.take_in_hand(g.w.people.captain),awake=18); g.T('sleep')
while g.w.clock.ship_time.strftime('%H:%M')<'23:20': g.w.run(60)
for e in list(g.w.log)[n:]:
    print('  ',str(e.ship_time)[11:19],e.severity.value,e.kind,f'[{e.actor}]',one(e.text,130))
