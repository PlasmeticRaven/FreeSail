# an observed world whose view follows a ship: a true replay must say nothing of a parting
import json,sys,pathlib; sys.path.insert(0,'.')
from freesail.core import replay
from freesail.api.session import ship_factory
from freesail.world.scenarios import begin, load_scenario, make_scenario_world
D=pathlib.Path(sys.argv[1]); D.mkdir(exist_ok=True,parents=True)
def look(tag,w):
    L=lambda g:[(e.tick,e.kind,e.text) for e in g.log.all()]
    d=json.loads(json.dumps(w.save())); print('##',tag,'| followed',w.followed,'his_body',getattr(w,'his_body','-'),'his_moves',d.get('his_moves'),'player_in',d.get('player_in'),flush=True)
    for how in ('transcript','acts'):
        for to in (None,w.clock.tick-30):
            b=d['build'] if how=='transcript' else {'name':'another','rules':'0000aaaa1111bbbb'}; q=D/'q.json'; q.write_text(json.dumps(d|{'build':b,'builds':[b]}))
            try: g,rep=replay.load_report(q,ship_factory,until_tick=to)
            except Exception as e: print('  ',how,to,type(e).__name__,str(e)[:400],flush=True); continue
            T=g.clock.tick; A=[e for e in L(w) if e[0]<=T]; B=L(g)
            print('  ',how,to,'followed',g.followed,'moves',g.his_moves,'log same',A==B or (len(A),len(B)),[x[:300] for x in rep.words],flush=True)
            if to is None:
                p=json.loads(json.dumps(g.save())); q.write_text(json.dumps(p))
                try: g2,r2=replay.load_report(q,ship_factory); print('     its own next save: followed',g2.followed,g2.his_moves,[x[:300] for x in r2.words],flush=True)
                except Exception as e: print('     next',type(e).__name__,str(e)[:400],flush=True)
sf=load_scenario("data/scenarios/the-channel-observed.yaml"); w=make_scenario_world(sf); begin(w,sf)
w.run(60); look('no ship followed',w)
w.follow('Two Brothers'); w.run(60); look('follows the Two Brothers',w)
w.submit('set the royals'); w.run(60); look('and gives her an order',w)
w.follow('nobody'); w.run(60); look('and follows nobody',w)
