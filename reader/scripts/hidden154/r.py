import sys,os; WX=sys.argv[1]; sys.argv=['x','none']
exec(open(os.environ['S']+'/dz/f.py').read())
import tests.test_known_truths as K
_o=_sea_at
def _sea_at(*a,**k):
    k.pop('weather',None); k['climatology']=True; k['sky']={'weather':'fine','visibility':'the horizon'}; return _o(*a,**k)
PN[0]=.25; w,f,_=fight(.25,wait=1500); c=f.crew; go(w,f,120); b_=battery_of(w.ship)
print(WX,'engaged',b_.target,str(b_.mode),'rounds',b_.rounds_fired)
if WX=='fog':
    w.game_scenario.sky={'weather':'fog','visibility':'a cable'} if hasattr(w,'game_scenario') else None; w.scenario.sky={'weather':'fog','visibility':'a cable'}; go(w,f,80)
look=w.lookout; sees=lambda:(look.sees_her(w,f) if hasattr(look,'sees_her') else bool([s for s in look.sightings if s.feature.modern==f.id and s.seen_as=='sail']))
t0=w.clock.tick; ts=None
for i in range(120):
    go(w,f,20)
    if ts is None and (f.struck or c.ship.extra.get('struck')): ts=w.clock.tick; r0=b_.rounds_fired; hurt0=sum(1 for s in c.ship.extra['crew'].sailors if s.hurt); print('she strikes at',ts-t0,'seen',sees(),'rounds then',r0)
    if ts and w.clock.tick-ts>=600: break
    if w.ship.extra.get('struck'): print('WE struck at',w.clock.tick-t0); break
if ts: print('ten minutes after she struck: rounds of ours into her',b_.rounds_fired-r0,'| her hurt',hurt0,'->',sum(1 for s in c.ship.extra['crew'].sailors if s.hurt),'| mode',str(b_.mode)); log(w,ts-30,'struck|action.fired',n=150,lim=12)
