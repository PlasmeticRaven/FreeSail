exec(open(__import__('os').environ['S']+'/dz/f.py').read())
from tests.test_knowledge import Fake,call,reply
from freesail.agents import agent as A; from freesail.agents.harness import Harness
so=lambda t: reply('',call('submit_order',text=t))
mk=getattr(A,sys.argv[1]); orders=sys.argv[2].split('|'); told=sys.argv[3] if len(sys.argv)>3 else ''
w,f,_=fight(foe_fires=False); w.ship.extra['battery'] and None; go(w,f,30); F=Fake([reply('Aye.')]+[so(o) for o in orders]+[reply('Done.')]*6); h=Harness(w,mk(A.SamplingPolicy.in_lockstep(60,'urgent'),36000,world=w),F); h.model_name,h.door='the fake','runner'; h.start(); t=w.clock.tick
[q(w,x) for x in told.split('@') if x]
go(w,f,int(sys.argv[4]) if len(sys.argv)>4 else 40); print('asked',len(getattr(F,'seen',getattr(F,'calls',[])) or []));print(sys.argv[1:],bt(w)); log(w,t,'guns|order|piped|crew.q|agent|leave|ask',n=230,lim=12)
