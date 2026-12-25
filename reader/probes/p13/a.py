import json,sys,pathlib,itertools
sys.path.insert(0,'.')
from tests.test_leaving_for_good_holds import *
from tests.test_leaving_for_good_holds import _held,_leaves,_loaded,_on_watch,_barred,_held_to
tmp=pathlib.Path(sys.argv[1]); tmp.mkdir(exist_ok=True,parents=True)
J=lambda w: json.loads(json.dumps(w.save()))
def show(tag,got,rep):
    print(tag,'| tick',got.clock.tick,'| watch',_on_watch(got),'| barred',_barred(got),'| kept',[(k['station'],k['leaving']['tick']) for k in got.leavings_kept or []]);
    for l in _held_to(rep) if rep else []: print('    LINE',l)
    print('    WHY',seating(got,'captain',GONE).why[:260])
w=frigate_world(); h=_held(w,WATCH,GONE); w.run(50); L=_leaves(w,h)
h.reseat(Fake([Reply()],loop=True),identity='the second',door='runner'); w.run(120)
d=J(w); print('left',L,'end',w.clock.tick)
for r1 in ROADS:
    g,rep=_loaded(d,tmp,r1,None); g.run(30); d2=J(g)
    print('== first road',r1,'d2 transcript lens',[len(a['transcript']) for a in d2['agents']],[ (a.get('first_model_name'),a.get('model_name'),a.get('state')) for a in d2['agents']])
    for r2 in ROADS:
        try: g2,rep=_loaded(d2,tmp,r2,45)
        except AssertionError: 
            print('  road differs'); continue
        show(f'  load {r1}->{r2} at 45',g2,rep)
        g2.run(40); show('   ran on 40',g2,None)
