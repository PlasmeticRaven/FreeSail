from lib import *
from lib import _officer_seated
import tests.test_knowledge as K
print('-- a model officer asks, the captain answers by the tool')
for asks in('whether it is too dark to tack ship','if I am to call you before we tack ship','whether I may tack ship'):
    K.ASKED='ask the captain '+asks; w,h,s,_g=K._asks_and_is_answered('a model',False); r=str(tools.call(w,h.station.name,'answer',{'text':'Yes'})); print('  ',asks,'| Yes ->',r[:230],'| may tack',tools.told_order(w,s.station.name,'tack ship'))
w,h=seated('you may tack ship','tell the officer no, wait'); print('-- you may tack ship; no, wait ->',tools.told_order(w,OFFICER,'tack ship'))
w=world_at(); h=_officer_seated(w); w.run(5); h.pause('the test'); print('-- paused:',w.submit('go below').text,h.agent.deck)
if sys.argv[1:]:
    from freesail.core import replay as R; from freesail.api.session import ship_factory; from pathlib import Path
    g,rep=R.load_report(Path(os.environ['S']+'/lv/old.lt.json'),ship_factory,replay_anyway=True); a=g.agents[OFFICER].agent; print('-- old save by',rep.how,'| grants:',[(x.verb,getattr(x,'thing',None)) for x in g.agents[OFFICER].grants()][-3:],'| judged Mr Harvey:',repr(tools.judge(g,OFFICER,'send for Mr Harvey')[1])[:200],'| Mr Ward:',repr(tools.judge(g,OFFICER,'send for Mr Ward')[1])[:60])
