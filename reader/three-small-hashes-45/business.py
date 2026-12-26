# ruff: noqa
"""test_crews's own beginning: a trader of the port's business, set down near us. python business.py (cwd a tree)"""
from tests.test_crews import *
from freesail.ship.parts import ground_tackle
w=world_at(49.5,-5.5,business="on"); w.submit("heave to")
live={v.id:v for v in w.vessels.vessels}
tr=[v for v in (live[d.id] for d in w.business.drawn if d.id in live) if v.brain is not None and v.brain.intent.kind=="trade"]
print("traders and their plans:",[(v.name,str((v.plan or [("-",)])[0]),v.state) for v in tr][:8])
v=tr[0]; v.position=w.position.advanced(0.0,1000.0); print("moved:",v.plan[:2],v.state); w.run(61); c=v.crew
print("met: plan",str(v.plan[:1])[:90],v.state,c.captain.state,"at_anchor",c.at_anchor,"down",sum(a.state.value=="down" for a in ground_tackle(c.ship).anchors),"depth",c.chart.depth_at(c.position))
e=w.world_order(f'ship "{v.name}": order heave to for a watch'); print(e.data["result"],e.text)
print([x.text[:150] for x in c.log][-5:])
