from lib import *
P=print
TWO=('ship: a merchant brig "Anna" of Britain at 49 45 N 5 30 W, bound for Falmouth','ship: a cutter "Bess" of Britain at 49 45.1 N 5 30 W, bound for Falmouth','ship "Anna": intent bound for Falmouth','ship "Bess": intent bound for Falmouth','ship "Anna": order heave to for a watch','ship "Bess": order heave to for a watch')
ck=make("crewed",TWO)
from freesail.agents.agent import STATION_FACTORIES
from freesail.agents.harness import harnesses_of
class Late:
    context_window=0; name='late'
    def __init__(s): s.next=None
    def reply(s,turns): r,s.next=s.next,None; return r
def lateboss(w):
    from freesail.agents import director as DD
    from tests.test_director import DIRECTOR, SESSION_DIRECTOR
    h=Harness(w,STATION_FACTORIES[DIRECTOR](SamplingPolicy.in_lockstep(NEVER,"notable","urgent"),world=w),Late(),session_kind=SESSION_DIRECTOR,save=lambda a,b:None); h.model_name,h.door="late","mcp"; h.start(); return h
P('== the floor the director\'s (thinking): three hails meanwhile, then it stands by')
for u in('a watch','a hail'):
    w=load(ck); dh=lateboss(w); w.run(2); P('  floor',dh.floor); A=K.station_world(w,"Anna")[1]
    if dh.floor=='model': dh.deliver(Reply()); 
    D.player_word(w,"look about you"); w.run(2); P('  floor',dh.floor); k=len(data(dh))
    A.submit("hail the Bess: far one",actor="the captain"); w.run(5); w.submit("hail the brig: near two"); w.run(5); A.submit("hail the Bess: far three",actor="the captain"); w.run(5)
    dh.deliver(sb(u)); w.run(2)
    P('  then stands by',repr(u),'->',dh.agent.standing_by,'floor',dh.floor)
    for t in data(dh)[k:]: P('    turn',t['tick'],t.get('reason'),'| word',[m for m in('far one','near two','far three') if m in str(t.get('word'))],'| heard',[m for m in('far one','near two','far three') if m in str(t.get('heard'))])
P('== a model seated as the Amazon\'s captain hails twice (director on a watch)')
w=load(ck); 
def act(last,_t):
    if 'hail them' in str(last.get('word') or ''): return reply("",call("submit_order",text=HAIL))
    return Reply()
h=seat(w,captain,act); w.run(2); dh=director(w,"a watch")
for i in(1,2):
    at=w.clock.tick; h.add_word('hail them','a word'); w.run(3); P('   hail',i,[(x.get('reason'),(x.get('word') or '')[:110]) for x in woke(dh,at)]); again(w,dh,'a watch')
P('== the player follows the Nancy; the rules captain of the Amazon left behind; hails both ways')
w=load(ck); dh=director(w,"a watch"); 
P("  ",str(D.direct(w,"follow \"Nancy\"",by="t"))[:160]); w.run(3)
if not dh.agent.standing_by: again(w,dh,"a watch")
N=w.own; P("   followed now",N.ship.name)
at=w.clock.tick; e=N.submit("hail the Amazon: what ship is that?",actor="the captain"); w.run(3); P("   Nancy hails the Amazon:",e.text[:200]); P("   ",[(x.get("reason"),(x.get("word") or "")[:140]) for x in woke(dh,at)])
if not dh.agent.standing_by: again(w,dh,"a watch")
at=w.clock.tick; e=w.first_hull.submit(HAIL); w.run(3); P("   the Amazon hails the Nancy:",e.text[:200]); P("   ",[(x.get("reason"),(x.get("word") or "")[:140]) for x in woke(dh,at)])
P('== a trunk save opened on the stage')
w=load(Path(os.environ['S'])/'hl'/'old.ckpt'); dh=[h for _,h in harnesses_of(w) if h.station.name=='director'][0]
P('   has hails_told',hasattr(dh.agent,'hails_told'),'standing by',dh.agent.standing_by); dh.model=Fake([],when_done=Reply())
at=w.clock.tick; w.submit(HAIL); w.run(3); P('   woken',[x.get('reason') for x in woke(dh,at)])
P('== a paused director; and none seated: no error')
w=load(ck); dh=director(w,"a watch"); dh.pause("t"); w.run(1); e=w.submit(HAIL); w.run(3); P('  ',e.kind,'word kept:',bool(dh.agent.word))
P('== wordings that are not a hail, at the director and at a ship')
for u in("a hail of shot","hailstones","the hail stops","a ship hails and we answer","a hail from a boat","every hail","each hail","all hails","hails","a hail; or a watch","a hail or a ship hails us","a hail unless at night"):
    w=load(ck); dh=director(w,u); r=[str(x) for x in results(dh)]; P('  ',repr(u),'taken' if dh.agent.standing_by else 'refused', getattr(dh.agent.stand_by,'words','') if dh.agent.standing_by else '')
