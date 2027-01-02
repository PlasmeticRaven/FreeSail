"""V77: a ship that strikes unseen within a boat's pull: possession with no name; a fight into a fog and out. From a tree's root."""
import sys; sys.argv=['x']; exec(open("/tmp/claude-0/s/189813301343/scratchpad/p75/served.py").read().split("w,v=scene(); g=Log")[0])
from freesail.world.geo import destination
w,v=scene(); g=Log(w); p=destination(w.position,150.0,0.7*1852); p=(p.lat_deg,p.lon_deg); hold(w,v,p,2); g.new(); w.game_scenario.sky={"weather":"fog","visibility":"a cable"}; hold(w,v,p,3)
print('rule',has(w,v),'|',w.submit('take possession').text[:200]); v.struck=True; hold(w,v,p,2); print('struck unseen: log',g.new(kinds=('action','lookout.s'))); print(w.submit('take possession').text[:300]); print(w.submit('take possession of the Renard').text[:250]); print(w.submit('the prizes').text[:200])
w.game_scenario.sky={"weather":"fine","visibility":"the horizon"}; hold(w,v,p,2); print('clear:',g.new(kinds=('action','lookout.s','prize')))
