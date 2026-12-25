# woken by a danger the sea made: saved asleep before it, and just after; every road; the waking once. And the log about the landfall, abed from the deck or the cabin
import os,sys; ship,frm=sys.argv[1],sys.argv[2]; sys.argv[1:]=['x',ship]; exec(open(os.environ['S']+'/r/lib.py').read())
import json; from pathlib import Path; from tests.test_people import _behind
g=at_sea(ship,21,pos={"lat_deg":49.90,"lon_deg":-5.20},wind=14.0); g.T('steer north')
if frm=='cabin': g.T('go below')
g.run(3*3600//4,show='xx'); _behind(g.w,g.w.needs.take_in_hand(g.w.people.captain),awake=18); g.T('sleep'); g.run(120,show='xx')
def go(g,label,saveit=True):
    a=g.w.people.captain; k=0
    while a.needs and a.needs.asleep and k<150: g.w.run(60); k+=1
    told=[one(e.get('text'),90) for e in g.seen if str(e.get('kind','')).startswith('needs')]; g.seen=[]
    print('  ',label,'woke',g.t(),a.where,'| told',told,'|',[(str(e.ship_time)[11:16],one(e.text,90)) for e in list(g.w.log)[-6:] if e.kind=='report.called' or e.severity.value=='urgent'])
def roads(g,label):
    p=Path(tempfile_()); replay.save_to_file(g.w,p); d=json.loads(p.read_text()); out=[]
    for road in('checkpoint',replay.BY_TRANSCRIPT,replay.BY_ACTS):
        x=replay.load_report(p,ship_factory)[0] if road=='checkpoint' else replay.replay(d,ship_factory,road=road)
        q=G.__new__(G); q.w=x; q.d=Driver(x,compression=60.0); q.seen=[]; q.d.add_listener(q.hear); q.n=len(x.log); q.quiet=False
        c=x.people.captain; print('  ',label,road,'log same',x.log.digest()==g.w.log.digest(),'captain',c.where,'asleep',repr(c.needs.asleep) if c.needs else None); out.append((road,q))
    return out
def tempfile_():
    import tempfile; return tempfile.mktemp(suffix='.json')
early=roads(g,'saved asleep:'); go(g,'PLAY')
for r,q in early: go(q,r); print('      then log same as play',q.w.log.digest()==g.w.log.digest())
g.w.run(300)
for r,q in roads(g,'saved woken:'): q.w.run(600); print('     told again?',[e.get('text') for e in q.seen if str(e.get('kind','')).startswith('needs')],q.w.people.captain.where)

if frm=='deck': pass

if frm=='deck': print('  after the danger woke the sleeper:'); g.T('take in the jib','heave the log')
