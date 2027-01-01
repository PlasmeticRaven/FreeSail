from lib import *
for at in ((49.95,-5.20),(49.5,-5.4)):
  for first in (None,'set plain sail','weigh anchor'):
    w=sea('brig',at=at); print(at,first,'at anchor',w.at_anchor if hasattr(w,'at_anchor') else None, w.submit('where am I').text[:160]); 
    if first: print('   ',w.submit(first).text[:120]); w.run(600)
    w.submit('sweep her'); w.run(240); e=w.submit('steer 120'); w.run(1500); print('   ',kn(w),sw(w),round(math.degrees(w.ship.dyn.heading))%360,'grounded',[x.text[:80] for x in w.log if x.kind=='ship.aground'],e.text[:120])
