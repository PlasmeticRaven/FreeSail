from lib import *
from freesail.core import replay as R
from freesail.api.session import ship_factory
import pathlib,tempfile
print('=== S a seated officer, a save, and the rescued afterwards')
w,v,h=two_frigates(); us=w.players; hl=h.people.find('the first lieutenant')
goes(w,'Lynx',hl.name,'the frigate'); wait(w,lambda: hl.hull==us.id and not h.dealings.boat.away)
ask(w,us,f'give the letter to {hl.name}')
end(w,v,h,'founders')
from freesail.agents import Fake,Harness,Reply,SamplingPolicy
from freesail.agents.agent import officer
from freesail.orders import free
H=Harness(us,officer(SamplingPolicy.in_lockstep(60,'urgent'),world=us),Fake([Reply()],loop=True),save=lambda _w,_y:None); H.model_name,H.door='the fake','runner'; H.start(); w.run(70)
import json
txt=json.dumps([t.content if isinstance(t.content,(dict,str)) else str(t.content) for t in H.turns],default=str); print('   the officer is told of him:',hl.name in txt, '| of the Lynx by name:', 'Lynx' in txt)
i=txt.find(hl.name); print('   ',txt[max(0,i-60):i+160] if i>=0 else '')
d=pathlib.Path(tempfile.mkdtemp(dir=os.environ['S']+'/p151')); H.agent.released=True
R.save_to_file(w,d/'a.json')
for how in('checkpoint','replay'):
    if how=='replay': R.checkpoint_path(d/'a.json').unlink()
    try:
        g,rep=R.load_report(d/'a.json',ship_factory,replay_anyway=True); print('  ',how,'->',rep.how, [ (p.name,p.hull) for k,x in g.registry.by_home.items() if k not in g.hulls for p in x], g.submit(f'where is {hl.name}').text[:120], g.log.digest()==w.log.digest(), letters(g))
    except Exception as e: print('  ',how,type(e).__name__,str(e)[:200])
print('   dispatches of him:'); ask(w,us,f'send {hl.name} to the gunroom','the people')
