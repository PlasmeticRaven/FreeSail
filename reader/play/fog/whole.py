"""Plays one of the scripts here and then prints every line of every hull's log and a digest of each. whole.py SCRIPT K ARGS"""
import sys,hashlib,gc; f=sys.argv[1]; sys.argv=sys.argv[1:]; g={'__name__':'__main__'}
exec(compile(open(f).read(),f,'exec'),g)
from freesail.core.world import World
ws=[x for x in gc.get_objects() if type(x) is World and getattr(x,'hulls',None)]
for i,w in enumerate(sorted({id(x):x for x in ws}.values(),key=lambda x:(x.clock.tick,len(x.log)))):
    for h in w.hulls.values():
        L=[(e.tick,e.kind,e.text) for e in h.log]; print('LOG',i,h.id,w.clock.tick,len(L),hashlib.sha256(repr(L).encode()).hexdigest()[:20],'weather',h.conditions.sky if h.conditions else None,round(h.wind.base_speed,6) if h.wind else None)
        for e in L: print('  |',*e)
