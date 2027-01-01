from lib import *
from lib import _officer_seated
from freesail.core import replay as R
from freesail.api.session import ship_factory
from pathlib import Path
G=Path(os.environ['S']+'/lv'); mode=sys.argv[1]; f=G/f'old.{sys.argv[2]}.json'
Q=['send for Mr Harvey','send for Mr Ward','tack ship','steer west','set the royals']
def st(w,t): h=w.agents[OFFICER]; print('  ',t,'| deck',h.agent.deck,'| leaves',leaves(h),'|',{q:tools.told_order(w,OFFICER,q) for q in Q}); 
if mode=='make':
    w=world_at(); asks=[reply("",call("submit_order",text="ask the captain may I steer west?")),reply("",call("stand_by",until="a glass"))]; h=_officer_seated(w,asks); w.run(5)
    for o in('tell the officer aye','you may send for him','you may set the royals','go below'): print('  ',o,'->',w.submit(o).text[:170]); w.run(5)
    w.run(60); w.submit('go to the sick berth'); w.run(60); st(w,'as saved'); R.save_to_file(w,f)
    for e in w.log: 
        if e.kind in('captain.moved','person.moved','ship.command_devolved'): print('     ',e.text)
else:
    for how in('checkpoint','replay'):
        cp=R.checkpoint_path(f); off=Path(str(cp)+'.off')
        if how=='replay': cp.rename(off)
        try:
            g,rep=R.load_report(f,ship_factory,replay_anyway=True); print(' ==',rep.how,'|',' / '.join(rep.words)[-420:]); st(g,'opened')
            e=g.submit('send for Mr Harvey',actor=HIS); print('      officer sends for Mr Harvey:',e.text[:200]); print('      judged:',str(tools.judge(g,OFFICER,'send for Mr Harvey')[1])[:330])
            g.run(600); print('      plays on to',g.clock.tick)
        except Exception as x: print('  ',how,type(x).__name__,str(x)[:300])
        finally:
            if how=='replay': off.rename(cp)
