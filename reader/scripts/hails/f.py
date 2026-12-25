from lib import *
P=print
exec(Path(__file__).with_name('b.py').read_text().split("def allshown")[0].split("import re")[1]) if 0 else None
TWO=('ship: a merchant brig "Anna" of Britain at 49 45 N 5 30 W, bound for Falmouth','ship: a cutter "Bess" of Britain at 49 45.1 N 5 30 W, bound for Falmouth','ship "Anna": intent bound for Falmouth','ship "Bess": intent bound for Falmouth','ship "Anna": order heave to for a watch','ship "Bess": order heave to for a watch')
ck=make("crewed",TWO)
from freesail.api.session import ship_factory
P('== the director itself answers, by its own tool, and stands by in the same turn; and a hail 2 min later quiet')
w=load(ck)
def act(last,_t):
    if 'whose captain nobody holds' in str(last.get('word') or '') and 'the captain hails' in str(last.get('word')):
        return reply("",call("world_order",text='say as the captain of the Nancy: "From Guernsey, sir. And you?"'),call("stand_by",until="a watch"))
    return Reply()
dh=seat_director(w,Fake([sb("a watch")],loop=False,when_done=Reply()),every=NEVER); w.run(2)
dh.model=Fake([act],loop=True)
n=len(w.log); at=w.clock.tick; w.submit(HAIL); w.run(10)
for e in list(w.log)[n:]: P('  ',e.kind,'['+e.actor+']',e.text[:170])
P('   director turns',[x.get('reason') for x in woke(dh,at)],'standing by',dh.agent.standing_by)
P('   spent of the day:',[l[:200] for l in results(dh) and [json.dumps(r,default=str) for r in results(dh)][-4:]])
at=w.clock.tick; w.submit("hail the brig: the Amazon, on a cruise"); w.run(5); P('   player answers ->',[x.get('reason') for x in woke(dh,at)])
P('   far away:',str(D.direct(w,'say as the captain of the Bess: "Ahoy"',by='the director'))[:250])
P('   the Amazon\'s own:',str(D.direct(w,'say as the captain of the Amazon: "Ahoy"',by='the director'))[:250])
P('   the captain:',str(D.direct(w,'say as the captain: "Ahoy"',by='the director'))[:250])
P('== save in the middle of a quiet talk; three roads')
from freesail.core import replay as R
def same(a,b): return a.log.digest()==b.log.digest() and all(a.hulls[k].log.digest()==b.hulls[k].log.digest() for k in a.hulls) and [(e.kind,e.text) for e in D.log_of(a).entries]==[(e.kind,e.text) for e in D.log_of(b).entries]
w=hove_to_world(); D.set_brief(w,"quiet-passage",source="the test")
for x in (CREWED,'ship "Nancy": order heave to for a watch')+TWO: assert w.world_order(x).data.get('result')=='done'
w.run(125); dh=director(w,"a watch"); A=K.station_world(w,"Anna")[1]
A.submit("hail the Bess: word one",actor="the captain"); w.run(3)
if not dh.agent.standing_by: again(w,dh,"a watch")
A.submit("hail the Bess: word two",actor="the captain"); w.run(3)
D.direct(w,'say as the captain of the Bess: "And you?"',by='the director'); w.run(3); w.submit(HAIL); w.run(3)
D.direct(w,'say as the captain of the Nancy: "And you, sir?"',by='the director'); w.run(60)
P('   heard waiting',len(dh.agent.heard or []),'hails_told',getattr(dh.agent,'hails_told',None))
c=load(R.write_checkpoint(w,Path(tempfile.mktemp())))
from freesail.agents.harness import harnesses_of
P('   checkpoint: same',same(w,c),[(len(h.agent.heard or []),h.agent.hails_told) for _,h in harnesses_of(c)])
data_=json.loads(json.dumps(w.save()))
for road in(R.BY_TRANSCRIPT,R.BY_ACTS):
    try:
        x=R.replay(data_,ship_factory,road=road); P('  ',road,'same:',same(w,x))
    except Exception as ex: P('  ',road,'EXC',type(ex).__name__,str(ex)[:300])
P('== overheard: two ships that meet by their own captains in our sight fire `at a hail`?')
for ev in('a hail','hailed'):
    w=load(ck); w.submit(f'standing order "x": at {ev} then beat to quarters'); n=len(w.log)
    from freesail.core.events import Severity
    v=w.vessels.find("Nancy"); 
    w.record(Severity.NOTABLE,"sail.spoke","Two sail speak each other: (put in the log by the reader).",data={"id":v.id}); w.run(3)
    P('  ',ev,'at a sail.spoke line ->',[e.text[:80] for e in list(w.log)[n:] if 'standing order' in e.actor])
