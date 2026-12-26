# we lie in Carrick Road; a trader lies near us in port, at full detail; a day and more: does she weigh and sail? and one that has come to an anchor on passage
import sys,os; sys.path.insert(0,os.getcwd())
from tests.test_orders_places import in_falmouth
from tests.test_brains import put
from freesail.world.geo import bearing_and_distance as bd
N=os.path.basename(os.getcwd()); which=sys.argv[1]
w=in_falmouth(); w.crewed_settings={'stationed':'always','cap':0}; a=w.ports.ports['falmouth'].anchorage.position
v=put(w,'merchant brig','britain',a,'bound for Falmouth','trade tin from Plymouth to Falmouth' if which=='trade' else 'bound for Plymouth',name='Nancy')
w.run(60); v.position=a; v.brain.state,v.plan='in port',[('anchor','falmouth')]; w.run(1200); w.crewed_settings={'stationed':'always','cap':4}
print(N,which,'begins',v.plan[:1],v.brain.state); p0=v.position; last=None
for k in range(24*3):
    w.run(1200); c=v.crew; full=c is not None and c.shape=='full'; st=(c and c.shape,round(bd(p0,v.position)[1]/500)*500,c.captain.state if full else v.brain.state,full and c.at_anchor, full and bool(c.captain.state=='in distress'))
    if st!=last: print(N,w.clock.ship_time.strftime('%d %H:%M'),st,v.done); last=st
    if bd(p0,v.position)[1]>9000: break
if c: print([e.text[:130] for e in c.log if 'ground' in e.text or 'weigh' in e.text.lower()][:5])
