# A game with every kind of act in it, loaded to a middle moment by each road and run on an hour; the truth it is
# held to is the same game played live to that moment and then left alone (nobody at any model or key).
import json,sys,pathlib,time
sys.path.insert(0,'.')
from freesail.agents import Reply
from freesail.agents.fake import Fake, call
from freesail.agents.harness import Playback, harnesses_of
from freesail.api.session import ship_factory
from freesail.core import replay
from freesail.world.crews import station_world
from tests.test_clock_fault import ROADS
from freesail.agents import Harness, SamplingPolicy
from freesail.agents.remote import make_station
from tests.test_crews import hove_to_world
BRIG='ship: a merchant brig "X" of Britain at 49 30 N 5 29.8 W, bound for Falmouth, intent: bound for Falmouth'
def _held(w,station,every):
    h=Harness(w,make_station(w,station,SamplingPolicy(every_s=every)),Fake([Reply()],loop=True))
    h.model_name,h.door,h.save_fn=f"the {station}'s model aboard {w.ship.name}",'runner',lambda *_:None
    h.start(); return h
tmp=pathlib.Path(sys.argv[1]); tmp.mkdir(exist_ok=True,parents=True); HOUR=int(sys.argv[2]) if len(sys.argv)>2 else 3600
FINAL=len(sys.argv)>4
class Says(Fake):
    def __init__(s,script): super().__init__([s.act],loop=True); s.todo=list(script)
    def act(s,last,turns):
        if 'tool_results' in last or not s.todo: return Reply()
        return Reply(calls=tuple(s.todo.pop(0)))
class Slow(Fake):       # answers only from outside, between two ticks, as a live door's
    def __init__(s): super().__init__([Reply()],loop=True)
    def reply(s,turns): return None
O=lambda t: call('submit_order',text=t)
def play(until,cut=None):
    w=hove_to_world(); w.world_order(BRIG); hs={}
    def go(n):
        if cut is not None: n=min(n,cut)
        if n>w.clock.tick: w.run(n-w.clock.tick)
        return cut is None or w.clock.tick<cut
    go(30)
    a=hs['a']=_held(w,'captain',60); a.model=Says([[call('journal',note='cap one'),O('hail the X: what ship is that?')],[O('set the main topsail')],
        [O('hail the X: are you bound for Falmouth?')],[O('set the jib'),call('journal',note='cap five')],[O('say the captain is well')],[O('beat to quarters')],[call('stand_by',until='ten minutes')],[O('fill away')],[O('write a letter to the port admiral: "All is well with us."')]])
    b=hs['b']=_held(w,'second officer',60); b.model=Says([[call('journal',note='two one')],[call('stand_by',until='5 minutes')],[O('say the second is awake'),call('stand_by',until='ten minutes')],[O('say the second is awake again')],[call('stand_by',until='asleep below until called')]])
    X=station_world(w,'X')[1]
    x=hs['x']=_held(X,'captain',60); x.model=Says([[O('hail the Amazon: the X of London')],[O('set the main topsail')],[O('hail the Amazon: we are bound for Falmouth')],[O('heave to')],[O('hail the Amazon: good day')],[O('write a letter to the owners: "Fair passage."')]])
    def ev(t,f):
        if go(t): f()
    s=[None]
    def third(): s[0]=hs['c']=_held(w,'third officer',60); s[0].model=Slow()
    def deliver():
        h=s[0]
        if h.open_sample is not None: h.deliver(Reply(calls=(O('say the third is here'),call('journal',note='third note'))))
    ev(75,third)
    ev(140,deliver); 
    ev(200,lambda: w.submit('hail the X: the player speaks'))
    ev(260,lambda: b.door_act('stand_down','the driver stopped','the door'))
    ev(300,lambda: w.world_order('ship: a cutter "Bess" of Britain at 49 31 N 5 31 W, bound for Falmouth'))
    ev(330,lambda: b.reseat(Says([[O('say another second officer')],[call('journal',note='the other wrote')]]),identity='another',door='runner'))
    ev(360,lambda: _held(X,'officer of the watch',60).__setattr__('model',Says([[O('set the fore topsail'),call('journal',note='x watch')]])))
    ev(420,deliver)
    ev(450,lambda: w.submit('write a letter to my wife: "I am well."'))
    ev(480,lambda: x.door_act('leave','No more.','the opt_out tool',FINAL))
    ev(600,lambda: s[0].door_act('leave','','the opt_out tool',False))
    ev(700,lambda: w.submit('set the fore topsail'))
    go(until)
    if cut is not None:
        if FINAL and 'x' in hs and not hs['x'].agent.released: hs['x'].door_act('leave','No more.','the opt_out tool',True)
        for _,h in harnesses_of(w): 
            if not h.agent.released: h.model=Playback(w,[])
    return w
def lines(w,t): return {hu.ship.name:[(e.tick,e.kind,e.actor,e.text) for e in hu.log.all() if e.tick>t] for hu in w.hulls.values()}
def notes(w,t): return sorted((hu.ship.name,n,e.tick,e.kind,e.text) for hu in w.hulls.values() for n,h in hu.agents.items() for e in h.journal.entries if e.tick>t)
if __name__=='__main__':
    w=play(1100); d=json.loads(json.dumps(w.save())); print('end',w.clock.tick,'hulls',[h.ship.name for h in w.hulls.values()])
    for hu in w.hulls.values():
        for e in hu.log.all():
            if e.kind.startswith(('agent','order','hail','free','captain')) and e.kind!='agent.sampled': print('   PLAY',hu.ship.name,e.tick,e.kind,e.actor,e.text[:90])
    for to in [int(x) for x in sys.argv[3].split(',')]:
        t0=time.time(); c=play(to,cut=to); c.run(HOUR); A,N=lines(c,to),notes(c,to); print('=== to',to,'control lines',{k:len(v) for k,v in A.items()},'notes',len(N),round(time.time()-t0))
        for r in ROADS:
            b=d['build'] if r==replay.BY_TRANSCRIPT else {'name':'another','rules':'0000aaaa1111bbbb'}
            p=tmp/'g.json'; p.write_text(json.dumps(d|{'build':b,'builds':[b]})); g,rep=replay.load_report(p,ship_factory,until_tick=to)
            held=[x for x in rep.words if 'for good' in x or 'parted' in x]
            g.run(HOUR); B,M=lines(g,to),notes(g,to)
            print(r,rep.road,'log same as control',A==B,'notes same',N==M,[x[:140] for x in held])
            for k in sorted(set(A)|set(B)):
                a1,b1=A.get(k,[]),B.get(k,[])
                for x in [x for x in b1 if x not in a1][:12]: print('      only loaded ',k,x)
                for x in [x for x in a1 if x not in b1][:12]: print('      only control',k,x)
            for x in [x for x in M if x not in N][:8]: print('      note only loaded ',x)
            for x in [x for x in N if x not in M][:8]: print('      note only control',x)
