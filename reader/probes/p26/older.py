# a game of the waking's build (made by cross.py make), loaded here by each road: which wakes for hands it has, which the play had, and what the loader says.  older.py DIR
import sys,json,pathlib; sys.path.insert(0,'.')
from freesail.core import replay
from freesail.api.session import ship_factory
D=pathlib.Path(sys.argv[1]); T=[tuple(x) for x in json.loads((D/'log.json').read_text())]; W=lambda L:[(a,c.split('] ')[-1][:42]) for a,b,c in L if b=='agent.resumed' and 'hands' in c]; M=lambda L:[a for a,b,c in L if b=='evolution.manned']
print('play: wakes',W(T),'lines',M(T))
for f in ('mid','end'):
    d=json.loads((D/f'{f}.json').read_text())
    for how in ('checkpoint','as it is, no checkpoint','transcript','acts'):
        q=D/f'{f}.json' if how=='checkpoint' else D/'q.json'
        if how!='checkpoint':
            e=dict(d)
            if how=='acts': e|={'build':{'name':'another','rules':'0000aaaa1111bbbb'},'builds':[{'name':'another','rules':'0000aaaa1111bbbb'}]}
            q.write_text(json.dumps(e))
        try: g,r=replay.load_report(q,ship_factory) if how!='transcript' else (replay.replay(d,ship_factory,road=replay.BY_TRANSCRIPT),None)
        except Exception as x: print('##',f,how,type(x).__name__,str(x)[:400]); continue
        n=g.clock.tick; g.run(max(0,1860-n)); L=[(e.tick,e.kind,e.text) for e in g.log]; print('##',f,how,'at',n,'wakes',W(L),'lines',M(L)); [print('      ',x[:420]) for x in (r.words if r else [])]
