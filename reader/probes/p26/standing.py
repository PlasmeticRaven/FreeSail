# an officer stands by, of each kind, while his order waits for hands: what is written, is he woken, is he standing by still, and does his next turn have the line; and (b) an order behind other work whose turn finds no hands.  standing.py
import sys,json; sys.path.insert(0,'.')
from tests.test_officer import _hands_officer
def ev(w,t): return [(e.tick,e.kind,e.text[:105]) for e in w.log if e.tick>=t and (e.kind.startswith('agent.resumed') or e.kind=='evolution.manned' or (e.data or {}).get('told'))]
three=("set the mainsail","brace the yards square","brace the yards sharp up")
for until in sys.argv[1:]:
  for name,orders in (('a',("set the mainsail","brace the yards square")),('b',three)):
    w,h,ans,woken=_hands_officer(orders); w.run(2); t=w.clock.tick; h.stand_by(until); sb=h.agent.stand_by; n=len(h.turns); stood=None
    for _ in range(900):
        w.run(1)
        m=[e for e in w.log if e.kind=='evolution.manned']
        if m and stood is None: stood=(w.clock.tick,'standing by',h.agent.standing_by,'the same stand-by',h.agent.stand_by is sb,'turns taken',len(h.turns)-n)
    print(name,until,'|',stood,*ev(w,t),sep='\n    ',flush=True)
    w.record('urgent','land.close','Breakers right ahead!'); w.run(3); s=[x.content for x in h.turns if isinstance(x.content,dict) and x.content.get('log')]
    print('    next turns with the line:',sum('There are the hands now' in json.dumps(x['log'],ensure_ascii=False) for x in s),flush=True)
