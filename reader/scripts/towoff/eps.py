# each place whose tow was refused: the same place with a hair (a thousandth of a millimetre) more of the tide she is to have, and her own place shifted a yard
src=open(__import__('os').environ['S']+'/of/count2.py').read().split("for a,b,h,(k,f) in P[n::m]")[0]; exec(src)
from freesail.world.ground import Ground
real=Ground._she_may_lie
def eased(self,there,draught,tide_m,near=None): return real(self,there,draught-1e-6,tide_m,near)
tot=flip=0
for a,b,h,(k,f) in P[n::m]:
    Ground._she_may_lie=real; w=mk(ship,(a,b),h,k,f); w.run(5)
    if not w.ground.aground: continue
    if w.ground.to_deep_water() is not None: continue
    tot+=1; Ground._she_may_lie=eased; g=w.ground.to_deep_water(); u=w.ground._by_the_chart(w.position); far=[max(x for br in range(32) if (x:=w.ground._by_the_chart(w.position.advanced(r*math.sin(br*math.pi/16),r*math.cos(br*math.pi/16)))) is not None)-u for r in (10,20,50,100,185)]
    flip+=g is not None; print('EPS',ship,bank,round(a,5),round(b,5),h,'with a hair:',g and (round(math.degrees(g[0])),g[1]),'| least water under her keel, more by (m) at 10,20,50,100,185 m:',[round(x,1) for x in far]); sys.stdout.flush()
print('TOT',ship,bank,tot,flip)
