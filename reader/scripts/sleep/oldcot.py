# the plainest: on the trunk `go below`, `sleep`, `set the jib` (refused there), save; opened here
import os,sys; mode=sys.argv[1]; ship='topsail-schooner'; exec(open(os.environ['S']+'/r/lib.py').read()); import json; from pathlib import Path
p=Path(os.environ['S'])/'s'/'sv2'/'cot.json'
jib=lambda w:str(getattr(w.ship.sails['jib'],'state',''))
if mode=='write':
    g=at_sea(ship,14); g.run(75*60,show='xx'); g.T('go below','sleep'); g.run(180,show='xx'); g.T('set the jib'); g.run(300,show='xx'); print('played: jib',jib(g.w)); replay.save_to_file(g.w,p)
else:
    for road in('checkpoint',replay.BY_TRANSCRIPT,replay.BY_ACTS):
        x=replay.load_report(p,ship_factory)[0] if road=='checkpoint' else replay.replay(json.loads(p.read_text()),ship_factory,road=road)
        print('opened by',road,'| jib',jib(x),'|',[one(e.text,110) for e in x.log if 'jib' in e.text][:3])
