# where the save governed at the hand-over: played on, saved, loaded: the same game?  next.py SV SCENE CHANGE
import json,sys,pathlib
sys.path.insert(0,'.')
import importlib.util
argv=sys.argv; sys.argv=['x',argv[1]]; sp=importlib.util.spec_from_file_location('gov',argv[4]); G=importlib.util.module_from_spec(sp); sp.loader.exec_module(G); replay=G.replay
D=pathlib.Path(argv[1]); d=json.loads((D/f'{argv[2]}.json').read_text()); getattr(G,argv[3])(d); q=D/'l'/f'n_{argv[2]}.json'; q.write_text(json.dumps(d))
g,rep=replay.load_report(q,G.ship_factory); print('loaded',G.where(g)); t0=g.clock.tick
for t in ('set the royals','say I am here','trim the sails'): e=g.submit(t); print('   ',g.clock.tick,t,e.kind,e.text[:100]); g.run(20)
g.run(100); s=json.loads(json.dumps(g.save())); q.write_text(json.dumps(s)); print('his_moves',s.get('his_moves'),'player_in',s.get('player_in'))
for r in (replay.BY_TRANSCRIPT,replay.BY_ACTS):
    b=s['build'] if r==replay.BY_TRANSCRIPT else {'name':'another','rules':'0000aaaa1111bbbb'}; q.write_text(json.dumps(s|{'build':b,'builds':[b]}))
    h,rp=replay.load_report(q,G.ship_factory); print('== next load',r,G.where(h)); [print('    ',x[:600]) for x in rp.words]
    for k,hu in g.hulls.items():
        A=[(e.tick,e.kind,e.text) for e in hu.log.all()]; B=[(e.tick,e.kind,e.text) for e in h.hulls[k].log.all()] if k in h.hulls else []
        print('   ',hu.ship.name,'same' if A==B else 'DIFFERS'); [print('       only played ',x[0],x[1],x[2][:130]) for x in A if x not in B][:8]; [print('       only reloaded',x[0],x[1],x[2][:130]) for x in B if x not in A][:8]
